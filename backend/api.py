import html
import logging
import re
import time
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlparse

from datetime import datetime, timedelta, timezone

from fastapi import BackgroundTasks, Depends, FastAPI, Form, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, inspect, or_, text
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from backend import schemas
from backend.analysis.consensus import analyze_claim_with_consensus
from backend.analysis.engine import analyze_claim, _get_client, independence_bool, independence_label
from backend.sources.evaluator import institution_slot
from backend.sources.registries import lookup_source_all_registries
from backend.db.models import Base, Claim, EvaluatedSource, Judgment
from backend.db.rate_limit import check_and_increment, check_followup_rate_limit
from backend.db.session import SessionLocal, engine, get_session
from backend.db.storage import find_canonical_claim, merge_into_canonical

logger = logging.getLogger(__name__)

# ── Template helpers ──────────────────────────────────────────────────────────

_ROOT = Path(__file__).parent.parent


def _domain(url: str) -> str:
    try:
        host = urlparse(url).hostname or url
        return host.removeprefix("www.")
    except Exception:
        return url


def _rating_label(rating) -> str:
    key = getattr(rating, "value", str(rating))
    return {
        "verified":    "Claim is verified",
        "speculative": "Claim is speculative",
        "debunked":    "Claim is debunked",
        "missing":     "Insufficient evidence",
    }.get(key, key)


_BADGE_RE = re.compile(r'\[([A-Za-z]+): ([A-Z]+)\]')
_RESOLUTION_RE = re.compile(r'\[RESOLUTION:([^\]]+)\]')
_RESOLUTION_FALLBACKS: dict[str, str] = {
    "consensus.disagreement":        "Models disagreed. Consensus downgraded to SPECULATIVE.",
    "consensus.debunked_beats_missing": "Models disagreed. DEBUNKED signal prevails over MISSING.",
    "consensus.debunked_beats_speculative": "Models disagreed. DEBUNKED (≥3 independent counter-sources) prevails over SPECULATIVE.",
    "consensus.debunked_conflict_missing":  "Models disagreed. Independent sources both support and contradict the claim. Judgment withheld (MISSING).",
    "consensus.source_quality_claude":  "Models disagreed. Resolved by source quality — Claude’s rating applied (Primary/Independent sources present).",
    "consensus.source_quality_mistral": "Models disagreed. Resolved by source quality — Mistral’s rating applied (Primary/Independent sources present).",
    "consensus.polarity_margin_met":     "The models reached opposite verdicts. The verdict follows the analysis backed by substantially stronger independent sources.",
    "consensus.polarity_margin_not_met": "The models reached opposite verdicts with comparable source quality. The verdict defaults to Speculative.",
    "consensus.polarity_conflict_missing": "The models reached opposite verdicts with comparable source quality. Strong independent evidence points both ways; judgment withheld (Missing).",
    "consensus.no_sources_missing": "Models disagreed and no sources were found. Judgment withheld (Missing).",
    "consensus.single_model_claude":     "Judgment based on Claude alone — Mistral found no sources or did not respond.",
    "consensus.single_model_mistral":    "Judgment based on Mistral alone — Claude found no sources or did not respond.",
}

# Translated display labels for rating words inside [Model: RATING] badges.
# Loaded from locale JSON files (rating.* keys, first character capitalised).
# CSS classes always use the English lowercase value; only the visible label is translated.
def _load_rating_translations() -> dict[str, dict[str, str]]:
    import json as _json
    locales_dir = _ROOT / "frontend" / "locales"
    translations: dict[str, dict[str, str]] = {}
    for lang_dir in sorted(locales_dir.iterdir()):
        lang = lang_dir.name
        if lang == "en":
            continue
        translation_file = lang_dir / "translation.json"
        if not translation_file.exists():
            continue
        try:
            data = _json.loads(translation_file.read_text(encoding="utf-8"))
            rating = data.get("rating", {})
            if rating:
                translations[lang] = {k: v[0].upper() + v[1:] for k, v in rating.items() if v}
        except Exception:
            logger.warning("Failed to load rating translations for locale %s", lang)
    return translations

_RATING_TRANSLATIONS: dict[str, dict[str, str]] = _load_rating_translations()


def _render_model_badges(text: str, lang: str = "en") -> str:
    """Replace [Model: RATING] tags with styled rating-badge spans. Returns safe HTML.

    Rating words are translated to `lang` when a translation is available;
    CSS classes always use the English lowercase value so styling is unaffected.
    """
    escaped = html.escape(text)
    translations = _RATING_TRANSLATIONS.get(lang, {})

    def _badge(m: re.Match) -> str:
        model = m.group(1)
        rating_upper = m.group(2)
        rating_lower = rating_upper.lower()
        label = translations.get(rating_lower, rating_upper)
        return (
            f'<span class="rating-badge {rating_lower}" style="vertical-align:middle;margin-right:0.35em">'
            f'<span class="rating-dot"></span>'
            f'{model}: {label}'
            f'</span>'
        )

    result = _BADGE_RE.sub(_badge, escaped)

    def _resolution_span(m: re.Match) -> str:
        key = m.group(1)
        fallback = html.escape(_RESOLUTION_FALLBACKS.get(key, key))
        return f'<span data-i18n="{html.escape(key)}">{fallback}</span>'

    result = _RESOLUTION_RE.sub(_resolution_span, result)
    result = result.replace('\n\n', '<br><br>').replace('\n', '<br>')
    return result


templates = Jinja2Templates(directory=str(_ROOT / "frontend" / "templates"))
templates.env.filters["domain"] = _domain
templates.env.filters["rating_label"] = _rating_label
templates.env.filters["render_model_badges"] = _render_model_badges

# ── Background analysis state ─────────────────────────────────────────────────

_LOADING_MESSAGES = [
    {"key": "analyzing.searching",  "text": "Searching sources…"},
    {"key": "analyzing.evaluating", "text": "Evaluating independence…"},
    {"key": "analyzing.deriving",   "text": "Deriving rating…"},
]


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"

# claim_id → (http_status_code, human_message)
_analysis_errors: dict[str, tuple[int, str]] = {}

# temp_claim_id → canonical_claim_id, set after dedup completes so ui_poll can resolve
_claim_redirects: dict[str, str] = {}


_SOURCE_PASSTHROUGH = (
    "id", "claim_id", "url", "relevance_score", "excerpt",
    "full_text_snapshot", "anonymous", "anonymity_justification", "fetched_at",
    "supports_claim", "judgment_id",   # needed by _split_counted_sources (side of the source)
    "cited_by", "counted_for", "count_reason", "in_registry",   # persisted count (Marc 2026-12-12)
)


def _stored_view(source, entry: dict | None) -> object:
    """Render-time view of a row with a persisted count: the classification the rating used,
    plus registry_now_* when the registry differs now (review 2026-12-12)."""
    import types
    from backend.analysis.rating import SourceTier
    from backend.sources.registries import effective_tier

    ns = types.SimpleNamespace()
    for attr in _SOURCE_PASSTHROUGH:
        setattr(ns, attr, getattr(source, attr, None))
    stored_tier = source.tier if isinstance(source.tier, SourceTier) else SourceTier(source.tier)
    stored_label = source.independence_label or ("independent" if source.is_independent else "not_independent")
    ns.tier = stored_tier
    ns.is_independent = source.is_independent
    ns.independence_label = stored_label
    was_registered = getattr(source, "in_registry", None)
    # Not yet reviewed = the domain was not in the registry when the analysis ran.
    ns.is_unverified = was_registered is False
    ns.registry_now_tier = None
    ns.registry_now_label = None
    if entry is None:
        ns.affiliation_note = source.affiliation_note
        if was_registered:
            ns.registry_now_label = "not_in_registry"
        return ns
    ns.affiliation_note = source.affiliation_note or (entry.get("affiliation_note") if not source.is_independent else None)
    live_tier = SourceTier(effective_tier(entry))
    live_label = independence_label(entry["is_independent"])
    if was_registered is False or (live_tier, live_label) != (stored_tier, stored_label):
        ns.registry_now_tier = live_tier.value
        ns.registry_now_label = live_label
    return ns


def _apply_live_registry(source) -> object:
    """Return a render-time view of source with tier/independence from the current registry.

    The DB is append-only, so rows written before a registry update may carry stale
    tier or independence values.  When the domain is found in registry.json, override
    those fields so the UI always reflects the current curated classification.
    Returns the original object unchanged when the domain is not in the registry.

    Rows with a persisted count (cited_by set, migration 0004) instead keep the stored
    classification the rating used (_stored_view), with a note when the registry changed.
    """
    import types
    from backend.analysis.rating import SourceTier
    from backend.sources.registries import effective_tier

    entry = lookup_source_all_registries(source.url)
    if getattr(source, "cited_by", None):
        if entry is None and getattr(source, "in_registry", None) is not True:
            return source          # never registered: unchanged ("not yet reviewed")
        return _stored_view(source, entry)
    if entry is None:
        return source

    live_indep = independence_bool(entry["is_independent"])
    ns = types.SimpleNamespace()
    for attr in _SOURCE_PASSTHROUGH:
        setattr(ns, attr, getattr(source, attr, None))
    ns.tier = SourceTier(effective_tier(entry))   # neutral is never shown/sorted as primary
    ns.is_independent = live_indep
    ns.independence_label = independence_label(entry["is_independent"])
    ns.affiliation_note = entry.get("affiliation_note") if not live_indep else None
    # A registered domain is by definition verified.
    ns.is_unverified = False
    return ns


def _source_sort_key(s) -> tuple:
    """Five-bucket quality sort, then relevance descending within each bucket.

    Bucket 0 — Primary / Independent
    Bucket 1 — Primary / Not Independent
    Bucket 2 — Secondary / Independent
    Bucket 3 — Secondary / Not Independent
    Bucket 4 — Tertiary (Neutral, Unverified, or any)
    """
    tier = str(s.tier)
    indep = s.is_independent  # bool or "neutral"
    is_indep = indep is True  # neutral and False both map to not-truly-independent

    if tier == "SourceTier.PRIMARY":
        bucket = 0 if is_indep else 1
    elif tier == "SourceTier.SECONDARY":
        bucket = 2 if is_indep else 3
    else:
        bucket = 4
    return (bucket, -s.relevance_score)


def _sort_sources(sources: list) -> list:
    return sorted(sources, key=_source_sort_key)


def _counts_for_rating(source) -> bool:
    """Display rule: only primary/secondary sources at or above the relevance threshold
    can enter the rating. Tertiary sources (incl. unregistered ones) and low-relevance
    sources never count (see rating.counted_sources) and are listed separately as
    'not counted', so the visible source count matches what the rating is based on.
    """
    from backend.analysis.engine import MIN_RELEVANCE_SCORE
    tier = getattr(source.tier, "value", str(source.tier))
    if tier not in ("primary", "secondary"):
        return False
    return float(source.relevance_score or 0.0) >= MIN_RELEVANCE_SCORE


def _split_counted_sources(sources: list) -> tuple[list, list]:
    """Display mirror of THE RULE (rating.counted_sources), so the visible "counted" list
    matches what the rating is based on:
      - independent primary/secondary sources at or above the relevance threshold count;
      - per side (supporting / contradicting) at most ONE source from soft state and neutral
        sources together counts (shared extra place), and only when that side has ≥2
        independent counted sources (distinct institutions);
      - everything else (tertiary, low relevance, hard state sources, other not-independent
        sources, surplus soft state sources) is listed as "not counted".
    Order of the input list is preserved in both outputs.

    Judgments written after migration 0004 carry what the rating counted (cited_by /
    counted_for / count_reason, Marc 2026-12-12): for those the stored count is shown and
    nothing is re-derived; rows without cited_by are left out. The re-derivation below is
    only the fallback for older judgments.
    """
    if any(getattr(s, "cited_by", None) for s in sources):
        # Rows without cited_by in such a judgment (judgment_id NULL legacy rows) belong to
        # no count of this judgment and are left out (Marc 2026-12-12, decision a).
        counted = [s for s in sources if getattr(s, "counted_for", None)]
        rest = [s for s in sources if getattr(s, "cited_by", None) and not getattr(s, "counted_for", None)]
        return counted, rest
    from backend.analysis.engine import STATE_PRESSURE_FIELD
    from backend.sources.evaluator import institution_slot
    from backend.sources.registries import lookup_source_all_registries

    counted_ids: set[int] = set()
    indep_slots: dict[bool, set] = {True: set(), False: set()}
    soft: dict[bool, list] = {True: [], False: []}
    # NOTE: the institution-conflict rule (engine.count_sources) is NOT mirrored here: it
    # applies within ONE model's analysis, and stored rows do not record which model cited
    # them (Marc 2026-12-01, variant A: no badge until the counted ids are persisted).
    for s in sources:
        if not _counts_for_rating(s):
            continue
        side = s.supports_claim is not False
        if getattr(s, "independence_label", None) == "neutral":
            soft[side].append(s)   # shares the one extra place with soft state sources
            continue
        if s.is_independent:
            counted_ids.add(id(s))
            indep_slots[side].add(institution_slot(s.url) or s.url)
            continue
        entry = lookup_source_all_registries(s.url) or {}
        if entry.get("is_independent") is False and entry.get(STATE_PRESSURE_FIELD) is False:
            soft[side].append(s)
    for side, cands in soft.items():
        if cands and len(indep_slots[side]) >= 2:
            counted_ids.add(id(cands[0]))
    counted = [s for s in sources if id(s) in counted_ids]
    rest = [s for s in sources if id(s) not in counted_ids]
    return counted, rest


def _group_sources_by_domain(sources: list) -> list[dict]:
    """Group a sorted source list by root domain, preserving sort order."""
    seen: dict[str, list] = {}
    order: list[str] = []
    for source in sources:
        dom = institution_slot(source.url) or source.url
        if dom not in seen:
            seen[dom] = []
            order.append(dom)
        seen[dom].append(source)
    return [
        {"domain": dom, "sources": seen[dom], "is_multi": len(seen[dom]) > 1}
        for dom in order
    ]


def _deduplicate_after_analysis(claim_id: str, session) -> str | None:
    """After a completed analysis, merge into the canonical Claim if an identical one exists.

    Returns the canonical claim_id if a duplicate was found (and temp claim deleted), else None.
    The full analysis always runs first; this is storage-level dedup only.
    """
    claim = session.get(Claim, claim_id)
    if claim is None:
        return None
    canonical = find_canonical_claim(session, claim.text, exclude_id=claim_id)
    if canonical is None:
        return None
    merge_into_canonical(session, temp_id=claim_id, canonical_id=canonical.id)
    logger.info("Dedup: merged temp claim %s → canonical %s", claim_id, canonical.id)
    return canonical.id


def _run_analysis(claim_id: str, user_language: str | None = None) -> None:
    """Background task: runs analyze_claim then deduplicates at the storage level."""
    with SessionLocal() as session:
        try:
            analyze_claim(claim_id, session, user_language=user_language)
        except RuntimeError as exc:
            _analysis_errors[claim_id] = (503, str(exc))
            return
        except Exception as exc:
            logger.error("Background analysis failed for %s: %s", claim_id, exc, exc_info=True)
            _analysis_errors[claim_id] = (500, "Analysis pipeline failed.")
            return
        canonical_id = _deduplicate_after_analysis(claim_id, session)
        if canonical_id:
            _claim_redirects[claim_id] = canonical_id


def _run_consensus_analysis(claim_id: str, user_language: str | None = None) -> None:
    """Background task: runs analyze_claim_with_consensus then deduplicates at the storage level."""
    with SessionLocal() as session:
        try:
            analyze_claim_with_consensus(claim_id, session, user_language=user_language)
        except RuntimeError as exc:
            _analysis_errors[claim_id] = (503, str(exc))
            return
        except Exception as exc:
            logger.error("Background consensus analysis failed for %s: %s", claim_id, exc, exc_info=True)
            _analysis_errors[claim_id] = (500, "Analysis pipeline failed.")
            return
        _pre_dedup_count = session.execute(
            select(func.count()).select_from(EvaluatedSource).where(EvaluatedSource.claim_id == claim_id)
        ).scalar_one()
        logger.warning("[DEBUG dedup] claim_id=%s pre_dedup_source_count=%d", claim_id, _pre_dedup_count)
        canonical_id = _deduplicate_after_analysis(claim_id, session)
        logger.warning("[DEBUG dedup] claim_id=%s canonical_id=%s dedup_occurred=%s", claim_id, canonical_id, canonical_id is not None)
        if canonical_id:
            _migrated_count = session.execute(
                select(func.count()).select_from(EvaluatedSource).where(EvaluatedSource.claim_id == canonical_id)
            ).scalar_one()
            logger.warning("[DEBUG dedup] canonical_id=%s post_merge_source_count=%d", canonical_id, _migrated_count)
            _claim_redirects[claim_id] = canonical_id


_JUDGMENT_ADDCOLS = [
    ("analyst_secondary", "VARCHAR(128)"),
    ("consensus_rating",  "VARCHAR(11)"),
    ("models_agree",      "BOOLEAN"),
    ("model_claude",      "VARCHAR(64)"),
    ("model_mistral",     "VARCHAR(64)"),
    ("registry_version",  "VARCHAR(40)"),
    ("prompt_version",    "VARCHAR(16)"),
    ("claude_rating",     "VARCHAR(11)"),
    ("mistral_rating",    "VARCHAR(11)"),
]

_CLAIM_ADDCOLS = [
    ("political_leaning", "VARCHAR(10)"),
]

_EVALUATED_SOURCE_ADDCOLS = [
    ("independence_label", "VARCHAR(20)"),
    ("judgment_id", "VARCHAR(36)"),
    ("supports_claim",    "BOOLEAN"),
    ("cited_by",          "VARCHAR(20)"),
    ("counted_for",       "VARCHAR(20)"),
    ("count_reason",      "VARCHAR(200)"),
    ("in_registry",       "BOOLEAN"),
]


def _migrate_evaluated_sources() -> None:
    """Add columns introduced after initial schema creation to the evaluated_sources table."""
    with engine.connect() as conn:
        existing = {col["name"] for col in inspect(engine).get_columns("evaluated_sources")}
        for col, col_type in _EVALUATED_SOURCE_ADDCOLS:
            if col not in existing:
                conn.execute(text(f"ALTER TABLE evaluated_sources ADD COLUMN {col} {col_type}"))
                logger.info("DB migration: added evaluated_sources.%s", col)
        conn.commit()


def _migrate_judgments() -> None:
    """Add columns introduced by the ConsensusEngine to pre-existing databases."""
    with engine.connect() as conn:
        existing = {col["name"] for col in inspect(engine).get_columns("judgments")}
        for col, col_type in _JUDGMENT_ADDCOLS:
            if col not in existing:
                conn.execute(text(f"ALTER TABLE judgments ADD COLUMN {col} {col_type}"))
                logger.info("DB migration: added judgments.%s", col)
        conn.commit()


def _migrate_claims() -> None:
    """Add columns introduced after initial schema creation to the claims table."""
    with engine.connect() as conn:
        existing = {col["name"] for col in inspect(engine).get_columns("claims")}
        for col, col_type in _CLAIM_ADDCOLS:
            if col not in existing:
                conn.execute(text(f"ALTER TABLE claims ADD COLUMN {col} {col_type}"))
                logger.info("DB migration: added claims.%s", col)
        conn.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    _migrate_judgments()
    _migrate_claims()
    _migrate_evaluated_sources()
    yield


app = FastAPI(title="GradedFacts API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.mount("/static", StaticFiles(directory=str(_ROOT / "frontend")), name="static")


@app.post("/claims", response_model=schemas.ClaimOut, status_code=201)
def create_claim(body: schemas.ClaimCreate, session: Session = Depends(get_session)):
    claim = Claim(text=body.text, submitter_token=body.submitter_token)
    session.add(claim)
    session.commit()
    session.refresh(claim)
    return claim


@app.get("/claims/{claim_id}", response_model=schemas.ClaimDetailOut)
def get_claim(claim_id: str, session: Session = Depends(get_session)):
    claim = session.get(Claim, claim_id)
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    active_judgment = session.execute(
        select(Judgment)
        .where(Judgment.claim_id == claim_id, Judgment.is_active.is_(True))
        .order_by(Judgment.created_at.desc())
        .limit(1)
    ).scalar_one_or_none()

    return schemas.ClaimDetailOut(
        id=claim.id,
        text=claim.text,
        submitted_at=claim.submitted_at,
        active_judgment=schemas.JudgmentOut.model_validate(active_judgment) if active_judgment else None,
    )


@app.get("/claims/{claim_id}/history", response_model=schemas.ClaimHistoryOut)
def get_claim_history(claim_id: str, session: Session = Depends(get_session)):
    claim = session.get(Claim, claim_id)
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    rows = session.execute(
        select(Judgment)
        .where(Judgment.claim_id == claim_id)
        .options(joinedload(Judgment.revision))
        .order_by(Judgment.created_at)
    ).scalars().unique().all()

    judgments = [
        schemas.JudgmentHistoryOut(
            id=j.id,
            rating=j.rating,
            rationale=j.rationale,
            analyst=j.analyst,
            symmetry_report=j.symmetry_report,
            created_at=j.created_at,
            is_active=j.is_active,
            superseded_by=schemas.RevisionOut.model_validate(j.revision) if j.revision else None,
        )
        for j in rows
    ]

    return schemas.ClaimHistoryOut(
        id=claim.id,
        text=claim.text,
        submitted_at=claim.submitted_at,
        judgments=judgments,
    )


@app.get("/claims/{claim_id}/sources", response_model=list[schemas.SourceOut])
def get_claim_sources(claim_id: str, session: Session = Depends(get_session)):
    if not session.get(Claim, claim_id):
        raise HTTPException(status_code=404, detail="Claim not found")
    rows = session.execute(
        select(EvaluatedSource)
        .where(EvaluatedSource.claim_id == claim_id)
        .order_by(EvaluatedSource.relevance_score.desc())
    ).scalars().all()
    # Same current registry view as the result page (tier/independence of old rows).
    return [_apply_live_registry(r) for r in rows]


@app.post("/claims/{claim_id}/analyze", response_model=schemas.JudgmentOut, status_code=201)
def analyze_claim_endpoint(claim_id: str, session: Session = Depends(get_session)):
    claim = session.get(Claim, claim_id)
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    existing = session.execute(
        select(Judgment)
        .where(Judgment.claim_id == claim_id, Judgment.is_active.is_(True))
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="Claim already has an active judgment")

    try:
        return analyze_claim(claim_id, session)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:
        logger.error("Analysis pipeline failed for claim %s: %s", claim_id, exc, exc_info=True)
        raise HTTPException(status_code=500, detail="Analysis pipeline failed")


# ── HTML endpoints (HTMX + Jinja2) ───────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
def home(request: Request, session: Session = Depends(get_session)):
    return templates.TemplateResponse(request, "index.html", {
        "symmetry_counts": _get_symmetry_counts(session),
    })


@app.get("/methodology", response_class=HTMLResponse)
def methodology(request: Request):
    return templates.TemplateResponse(request, "methodology.html")


@app.get("/about", response_class=HTMLResponse)
def about(request: Request):
    return templates.TemplateResponse(request, "about.html")


def _get_symmetry_counts(session: Session) -> dict[str, int]:
    """Return left/right/none judgment counts for the last 30 days."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=30)
    rows = session.execute(
        select(Judgment.political_leaning, func.count(Judgment.id))
        .where(Judgment.created_at >= cutoff)
        .group_by(Judgment.political_leaning)
    ).all()
    counts: dict[str, int] = {"left": 0, "right": 0, "none": 0}
    for leaning, count in rows:
        key = leaning if leaning in counts else "none"
        counts[key] += count
    return counts


@app.get("/ui/symmetry-stats")
def ui_symmetry_stats(session: Session = Depends(get_session)):
    return JSONResponse(_get_symmetry_counts(session))


@app.post("/ui/analyze", response_class=HTMLResponse)
def ui_analyze(
    request: Request,
    background_tasks: BackgroundTasks,
    text: str = Form(""),
    lang: str = Form("en"),
    session: Session = Depends(get_session),
):
    if not check_and_increment(_client_ip(request), session):
        return templates.TemplateResponse(
            request,
            "partials/error.html",
            {"code": 429, "message": "You've used your 3 free analyses today. Pro plan coming soon."},
        )
    text = text.strip()
    if len(text) < 10:
        return templates.TemplateResponse(
            request,
            "partials/error.html",
            {"code": 400, "message": "Please enter at least 10 characters."},
        )
    user_language = lang.strip()[:10] or None
    logger.debug("analyze endpoint: lang=%r  user_language=%r", lang, user_language)
    claim = Claim(text=text[:2000])
    session.add(claim)
    session.commit()
    session.refresh(claim)
    background_tasks.add_task(_run_analysis, claim.id, user_language)
    return templates.TemplateResponse(
        request,
        "partials/analyzing.html",
        {
            "claim_id": claim.id,
            "lang": lang.strip()[:10] or "en",
            "loading_message": _LOADING_MESSAGES[0]["text"],
            "loading_key": _LOADING_MESSAGES[0]["key"],
        },
    )


@app.post("/ui/analyze/consensus", response_class=HTMLResponse)
def ui_analyze_consensus(
    request: Request,
    background_tasks: BackgroundTasks,
    text: str = Form(""),
    lang: str = Form("en"),
    session: Session = Depends(get_session),
):
    logger.debug("consensus endpoint received lang=%r", lang)
    if not check_and_increment(_client_ip(request), session):
        return templates.TemplateResponse(
            request,
            "partials/error.html",
            {"code": 429, "message": "You've used your 3 free analyses today. Pro plan coming soon."},
        )
    text = text.strip()
    if len(text) < 10:
        return templates.TemplateResponse(
            request,
            "partials/error.html",
            {"code": 400, "message": "Please enter at least 10 characters."},
        )
    user_language = lang.strip()[:10] or None
    logger.debug("consensus endpoint: lang=%r  user_language=%r", lang, user_language)
    claim = Claim(text=text[:2000])
    session.add(claim)
    session.commit()
    session.refresh(claim)
    background_tasks.add_task(_run_consensus_analysis, claim.id, user_language)
    return templates.TemplateResponse(
        request,
        "partials/analyzing.html",
        {
            "claim_id": claim.id,
            "lang": lang.strip()[:10] or "en",
            "loading_message": _LOADING_MESSAGES[0]["text"],
            "loading_key": _LOADING_MESSAGES[0]["key"],
        },
    )


@app.get("/ui/claims/{claim_id}/poll", response_class=HTMLResponse)
def ui_poll(
    claim_id: str,
    request: Request,
    lang: str = Query("en"),
    session: Session = Depends(get_session),
):
    # Resolve dedup redirect: if this temp claim was merged into a canonical one,
    # use the canonical claim_id for all subsequent lookups.
    resolved_id = _claim_redirects.get(claim_id, claim_id)

    if claim_id in _analysis_errors:
        code, message = _analysis_errors.pop(claim_id)
        return templates.TemplateResponse(
            request,
            "partials/error.html",
            {"code": code, "message": message},
        )

    claim = session.get(Claim, resolved_id)
    if not claim:
        return templates.TemplateResponse(
            request,
            "partials/error.html",
            {"code": 404, "message": "Claim not found."},
        )

    active_judgment = session.execute(
        select(Judgment)
        .where(Judgment.claim_id == resolved_id, Judgment.is_active.is_(True))
        .order_by(Judgment.created_at.desc())
        .limit(1)
    ).scalar_one_or_none()

    if not active_judgment:
        # Still running — return the loading partial so polling continues
        msg_idx = (int(time.time()) % 18) // 6
        return templates.TemplateResponse(
            request,
            "partials/analyzing.html",
            {
                "claim_id": claim_id,
                "loading_message": _LOADING_MESSAGES[msg_idx]["text"],
                "loading_key": _LOADING_MESSAGES[msg_idx]["key"],
                "lang": lang,
            },
        )

    sources = session.execute(
        select(EvaluatedSource).where(
            EvaluatedSource.claim_id == resolved_id,
            or_(
                EvaluatedSource.judgment_id == active_judgment.id,
                EvaluatedSource.judgment_id.is_(None),
            ),
        )
    ).scalars().all()
    logger.warning(
        "[DEBUG ui_poll] claim_id=%s resolved_id=%s sources_found=%d redirected=%s",
        claim_id, resolved_id, len(sources), resolved_id != claim_id,
    )

    judgments = session.execute(
        select(Judgment)
        .where(Judgment.claim_id == resolved_id)
        .options(joinedload(Judgment.revision))
        .order_by(Judgment.created_at.desc())
    ).scalars().unique().all()

    live_sources = [_apply_live_registry(s) for s in sources]
    sorted_sources = _sort_sources(live_sources)
    counted_sources, not_counted_sources = _split_counted_sources(sorted_sources)
    return templates.TemplateResponse(
        request,
        "partials/result.html",
        {
            "claim_text": claim.text,
            "judgment": active_judgment,
            "sources": counted_sources,
            "grouped_sources": _group_sources_by_domain(counted_sources),
            "not_counted_sources": not_counted_sources,
            "judgments": list(judgments),
            "lang": lang,
            "symmetry_counts": _get_symmetry_counts(session),
        },
    )


_FOLLOWUP_SYSTEM = (
    "You are a fact-checking assistant for GradedFacts, a politically independent platform. "
    "Answer the user's follow-up question about a fact-checked claim clearly and concisely. "
    "Stay grounded in the provided rating and rationale. Do not exceed three short paragraphs.\n\n"
    "RATING VOCABULARY RULE: GradedFacts uses exactly four ratings: VERIFIED, SPECULATIVE, "
    "DEBUNKED, MISSING. Never reference, suggest, or invent any other rating category — "
    "no 'misleading', 'partially true', 'mixed', 'unverified', 'disputed', or any other label. "
    "When discussing the rating, use only these four and their localized UI equivalents."
)


@app.post("/ui/followup", response_class=HTMLResponse)
def ui_followup(
    request: Request,
    claim_id: str = Form(""),
    followup_question: str = Form(""),
    lang: str = Form("en"),
    session: Session = Depends(get_session),
):
    if not check_followup_rate_limit(_client_ip(request), session):
        return HTMLResponse(
            '<p class="followup-error">You\'ve used your 1 free follow-up today.</p>'
        )

    followup_question = followup_question.strip()
    if len(followup_question) < 5:
        return HTMLResponse('<p class="followup-error">Please enter a question (at least 5 characters).</p>')

    claim = session.get(Claim, claim_id)
    if not claim:
        return HTMLResponse('<p class="followup-error">Claim not found.</p>')

    active_judgment = session.execute(
        select(Judgment)
        .where(Judgment.claim_id == claim_id, Judgment.is_active.is_(True))
        .order_by(Judgment.created_at.desc())
        .limit(1)
    ).scalar_one_or_none()
    if not active_judgment:
        return HTMLResponse('<p class="followup-error">No judgment found for this claim.</p>')

    try:
        client = _get_client()
        sources = session.execute(
            select(EvaluatedSource).where(EvaluatedSource.claim_id == claim_id)
        ).scalars().all()

        sources_block = ""
        if sources:
            lines = ["Sources used in this analysis:"]
            for i, src in enumerate(sources, 1):
                independence = (
                    src.independence_label
                    if src.independence_label
                    else ("independent" if src.is_independent else "not_independent")
                )
                lines.append(
                    f"{i}. URL: {src.url}\n"
                    f"   Tier: {src.tier.value}\n"
                    f"   Independence: {independence}\n"
                    f"   Relevance score: {src.relevance_score:.2f}\n"
                    f"   Excerpt: {src.excerpt or '(none)'}"
                )
            sources_block = "\n\n" + "\n\n".join(lines)

        user_msg = (
            f"Claim: {claim.text}\n\n"
            f"Fact-check rating: {active_judgment.rating.value.upper()}\n\n"
            f"Rationale: {active_judgment.rationale}"
            f"{sources_block}\n\n"
            f"Follow-up question: {followup_question}"
        )
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=512,
            system=_FOLLOWUP_SYSTEM,
            messages=[{"role": "user", "content": user_msg}],
        )
        answer = response.content[0].text
        answer_html = html.escape(answer).replace("\n\n", "<br><br>").replace("\n", "<br>")
        return HTMLResponse(f'<p class="followup-answer-text">{answer_html}</p>')
    except Exception as exc:
        logger.error("Follow-up Claude call failed for claim %s: %s", claim_id, exc, exc_info=True)
        return HTMLResponse('<p class="followup-error">Analysis service temporarily unavailable.</p>')
