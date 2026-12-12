import json
import logging
import re
import subprocess
import uuid
from pathlib import Path

import anthropic
from sqlalchemy import update

try:
    from langdetect import detect as _ld_detect, DetectorFactory as _LDFactory
    _LDFactory.seed = 0  # make detection deterministic across runs
    _LANGDETECT_AVAILABLE = True
except ImportError:
    _LANGDETECT_AVAILABLE = False

from backend.analysis.rating import (
    EpistemicRating, EvidenceSummary, MIN_VERIFIED_SOURCES, SourceTier, ThresholdCount,
    RULE_VERSION, apply_threshold_caps, counted_sources, derive_rating, threshold_met,
    MAX_SOFT_STATE_SOURCES, MIN_INDEPENDENT_FOR_SOFT,
)
from backend.config import settings
from backend.db.models import Claim, EvaluatedSource, Judgment
from backend.sources.agencies import detect_wire_agency, detect_wire_agencies
from backend.sources.evaluator import evaluate_source, institution_slot
from backend.sources.search import search_claim

logger = logging.getLogger(__name__)

# ── Language detection ────────────────────────────────────────────────────────

_LANG_NAMES: dict[str, str] = {
    "af": "Afrikaans", "ar": "Arabic", "bg": "Bulgarian", "ca": "Catalan",
    "cs": "Czech", "cy": "Welsh", "da": "Danish", "de": "German",
    "el": "Greek", "en": "English", "es": "Spanish", "et": "Estonian",
    "fa": "Persian", "fi": "Finnish", "fr": "French", "gl": "Galician",
    "gu": "Gujarati", "he": "Hebrew", "hi": "Hindi", "hr": "Croatian",
    "hu": "Hungarian", "id": "Indonesian", "it": "Italian", "ja": "Japanese",
    "kn": "Kannada", "ko": "Korean", "lt": "Lithuanian", "lv": "Latvian",
    "mk": "Macedonian", "ml": "Malayalam", "mr": "Marathi", "ne": "Nepali",
    "nl": "Dutch", "no": "Norwegian", "pa": "Punjabi", "pl": "Polish",
    "pt": "Portuguese", "ro": "Romanian", "ru": "Russian", "sk": "Slovak",
    "sl": "Slovenian", "so": "Somali", "sq": "Albanian", "sv": "Swedish",
    "sw": "Swahili", "ta": "Tamil", "te": "Telugu", "th": "Thai",
    "tl": "Filipino", "tr": "Turkish", "uk": "Ukrainian", "ur": "Urdu",
    "vi": "Vietnamese", "zh-cn": "Chinese", "zh-tw": "Chinese (Traditional)",
    "zh": "Chinese",
}


# ── Off-topic message i18n ────────────────────────────────────────────────────

_LOCALE_DIR = Path(__file__).parents[2] / "frontend" / "locales"

# Maps language display names (returned by _detect_language) to locale directory codes.
_LANG_NAME_TO_LOCALE: dict[str, str] = {
    "English": "en", "German": "de", "French": "fr", "Spanish": "es",
    "Italian": "it", "Portuguese": "pt", "Dutch": "nl", "Russian": "ru",
    "Chinese": "zh", "Chinese (Traditional)": "zh", "Japanese": "ja",
    "Korean": "ko", "Arabic": "ar", "Ukrainian": "uk", "Polish": "pl",
    "Swedish": "sv", "Turkish": "tr", "Hungarian": "hu",
}

# Explicit mapping for the 17 supported UI language codes (BCP-47 base tags).
# Separate from _LANG_NAMES (which is for langdetect output normalisation) so
# that UI language selection is not coupled to the langdetect code table.
# Also handles region-qualified tags (e.g. "pt-BR", "zh-CN") via prefix lookup.
_UI_LANGUAGE_CODES: dict[str, str] = {
    "en": "English", "de": "German", "fr": "French", "it": "Italian",
    "es": "Spanish", "pt": "Portuguese", "nl": "Dutch", "pl": "Polish",
    "sv": "Swedish", "ru": "Russian", "uk": "Ukrainian", "tr": "Turkish",
    "ar": "Arabic", "zh": "Chinese", "ja": "Japanese", "ko": "Korean",
    "hu": "Hungarian",
    "da": "Danish", "fi": "Finnish", "cs": "Czech", "ro": "Romanian", "el": "Greek",
}


def _resolve_ui_language(user_language: str) -> str:
    """Map a BCP-47 UI language code to the language name used by _get_locale_message().

    Tries the full tag first ("pt-BR"), then the base tag ("pt"), then falls back
    to English so pre-flight gates always produce a usable message.
    """
    lang = user_language.strip()
    if lang in _UI_LANGUAGE_CODES:
        result = _UI_LANGUAGE_CODES[lang]
        logger.warning("_resolve_ui_language: %r → %r", user_language, result)
        return result
    base = lang.split("-")[0].split("_")[0].lower()
    result = _UI_LANGUAGE_CODES.get(base, "English")
    logger.warning("_resolve_ui_language: %r (base=%r) → %r", user_language, base, result)
    return result

_OFF_TOPIC_FALLBACK = (
    "GradedFacts Politics checks political and factual claims. "
    "Please formulate a politically or factually relevant claim."
)
_SPECIFICITY_FALLBACK = (
    "This claim is too vague to fact-check. "
    "Please refine it with specific names, dates, actions, or allegations."
)
_NO_SEARCH_RESULTS_FALLBACK = (
    "No sources were found for this claim. "
    "Judgment withheld — GradedFacts does not judge from model memory."
)


def _get_locale_message(lang_name: str, key: str, fallback: str) -> str:
    """Load a keyed message from the frontend locale file for the given language."""
    locale_code = _LANG_NAME_TO_LOCALE.get(lang_name, "en")
    for code in (locale_code, "en"):
        try:
            data = json.loads((_LOCALE_DIR / code / "translation.json").read_text(encoding="utf-8"))
            msg = data.get(key, "")
            if msg:
                return msg
        except Exception:
            pass
    return fallback


def _get_off_topic_message(lang_name: str) -> str:
    return _get_locale_message(lang_name, "off_topic_message", _OFF_TOPIC_FALLBACK)


def _get_specificity_message(lang_name: str) -> str:
    return _get_locale_message(lang_name, "specificity_message", _SPECIFICITY_FALLBACK)


def _get_no_search_results_message(lang_name: str) -> str:
    return _get_locale_message(lang_name, "no_search_results_message", _NO_SEARCH_RESULTS_FALLBACK)


def _detect_language(claim_text: str) -> str:
    """Detect the natural language of the claim. Falls back to 'English' on any error."""
    if not _LANGDETECT_AVAILABLE:
        return "English"
    try:
        code = _ld_detect(claim_text)
        return _LANG_NAMES.get(code, "English")
    except Exception:
        return "English"


def _build_lang_instruction(lang_name: str) -> str:
    """Return a per-request language instruction string, or '' for English output."""
    if lang_name == "English":
        return ""
    return (
        f"IMPORTANT: The user's interface language is {lang_name}. "
        f"Write your entire response — rationale, all labels, all text — in {lang_name}, "
        f"regardless of what language the claim itself is written in."
    )


# ── Independence helpers ──────────────────────────────────────────────────────

def independence_bool(val) -> bool:
    """
    Convert the three-state is_independent value from evaluate_source() to a
    boolean suitable for DB storage and rating-derivation logic.

      True              → True   (independently verified)
      False             → False  (confirmed not-independent / compromised)
      "not_independent" → False  (tertiary confirmed not-independent)
      "neutral"         → True   (unregistered or registry-neutral; not confirmed compromised.
                                  Counting treats neutral separately — rating.ThresholdCount)
      anything else     → True   (safe default: don't downgrade unknown sources)
    """
    if val is False or val == "not_independent":
        return False
    return True


STATE_PRESSURE_FIELD = "political_pressure_documented"


def is_soft_state_source(src: dict) -> bool:
    """Not-independent state source WITHOUT documented political pressure (registry field
    political_pressure_documented=False). At most one may count toward a threshold, only
    alongside ≥2 independent sources (rating.counted_sources). Shared with consensus.py."""
    return (not independence_bool(src.get("is_independent", True))
            and src.get(STATE_PRESSURE_FIELD) is False)


def independence_label(val) -> str:
    """
    Return the three-state display label for is_independent.

      True / anything truthy except known strings → "independent"
      False                                        → "not_independent"
      "neutral"                                    → "neutral"
      "not_independent"                            → "not_independent"
    """
    if val == "neutral":
        return "neutral"
    if val is False or val == "not_independent":
        return "not_independent"
    return "independent"


# ── Source thresholds ─────────────────────────────────────────────────────────

# Hard cap on sources collected per claim.
MAX_SOURCES = 8


def _strong_source_domains(sources: list[dict]) -> set[str]:
    """Domains that have at least one relevant primary/secondary source.

    Shared by engine.py and consensus.py (same function object) so that domain dedup
    treats tertiary sources identically in both pipelines: a tertiary source whose
    domain appears here is ignored and never takes the domain slot.
    """
    domains: set[str] = set()
    for src in sources:
        if float(src.get("relevance_score", 0.0)) < MIN_RELEVANCE_SCORE:
            continue
        if src.get("tier") not in ("primary", "secondary"):
            continue
        d = institution_slot(src.get("url", ""))
        if d:
            domains.add(d)
    return domains

# Sources below this relevance score are stored but excluded from rating derivation.
MIN_RELEVANCE_SCORE = 0.6


# ── THE counting rule (shared by engine.py and consensus.py) ──────────────────
# One function, one loop: both pipelines call count_sources(), so they cannot drift
# apart again (review 6, 2026-12-01: consensus claimed the institution slot before the
# agency check, engine after it → same sources, different ratings).
import typing as _typing


class SourceCount(_typing.NamedTuple):
    verifying_tiers: list
    debunking_tiers: list
    has_independent_qualifying: bool
    independent_secondary_verifying: int
    verifying: "ThresholdCount"
    debunking: "ThresholdCount"
    verifying_quality: tuple      # (independent primary, independent secondary), neutral excluded
    debunking_quality: tuple
    conflicted_slots: frozenset   # institutions (slot) and agencies ("agency:<name>") cited both for and against
    # Per source (key: _status_key): ("counted", None) or (reason code, parameter) — persisted
    # on EvaluatedSource so the result page shows what the rating counted (Marc 2026-12-12).
    status: "dict | None" = None


COUNTED = "counted"


def _status_key(src: dict) -> tuple:
    """Key of a source in SourceCount.status: (URL, side) — the same side convention as
    count_sources (missing supports_claim = contradicting). A source without URL is keyed by its
    title, the same value the stored row uses as url."""
    return (str(src.get("url") or src.get("title") or ""), bool(src.get("supports_claim", False)))


def _count_fields(src: dict, statuses: dict, duplicate: bool) -> dict:
    key = _status_key(src)
    cited = [leg for leg, st in statuses.items() if st and key in st]
    if duplicate:
        return {"cited_by": ",".join(cited) or None, "counted_for": None, "count_reason": "duplicate_url"}
    counted = [leg for leg in cited if statuses[leg][key][0] == COUNTED]
    reason = None
    if cited and not counted:
        code, param = statuses[cited[0]][key]
        reason = f"{code}|{param}" if param else code
    return {"cited_by": ",".join(cited) or None, "counted_for": ",".join(counted) or None,
            "count_reason": (reason or None) and reason[:200]}


def source_count_fields(src: dict, statuses: dict, seen: set) -> dict:
    """Columns cited_by / counted_for / count_reason for ONE stored EvaluatedSource row.

    statuses: model leg ("claude" / "mistral") → SourceCount.status of that leg (or None).
    seen: keys already written for this judgment; a second row with the same key is stored
    as not counted ("duplicate_url"). Prefer annotate_source_rows, which gives the status to
    the copy that count_sources actually kept."""
    key = _status_key(src)
    dup = key in seen
    seen.add(key)
    return _count_fields(src, statuses, dup)


def annotate_source_rows(pairs: list, statuses: dict) -> None:
    """Set cited_by / counted_for / count_reason on stored rows. pairs: (row, source dict).

    The same URL on the same side is one source (_merge_duplicate_urls). Its status goes to
    the copy the merge kept (same choice, _duplicate_pick_key); the other copies are stored
    as "duplicate_url" (review 2026-12-12). Sources without URL are never merged. Also sets
    in_registry (domain in the registry when the analysis ran)."""
    groups: dict[tuple, list[int]] = {}
    for i, (_row, src) in enumerate(pairs):
        if src.get("url"):
            groups.setdefault(_status_key(src), []).append(i)
    kept = {k: min(idx, key=lambda i: _duplicate_pick_key(pairs[i][1])) for k, idx in groups.items()}
    from backend.sources.registries import lookup_source_all_registries
    for i, (row, src) in enumerate(pairs):
        dup = bool(src.get("url")) and kept[_status_key(src)] != i
        for k, v in _count_fields(src, statuses, dup).items():
            setattr(row, k, v)
        # Registry state at analysis time, for "registry updated since" on the result page.
        row.in_registry = bool(src.get("url")) and lookup_source_all_registries(src["url"]) is not None


def _count_rank(src: dict) -> tuple:
    """Total, model-order-independent processing order for the dedup steps:
    independent < soft state < neutral < everything else; then
    primary < secondary < tertiary; then URL and side as deterministic tie-breakers.

    Deliberately different from the DISPLAY order (api._source_sort_key: primary before
    secondary, regardless of independence — for the reader's overview, Marc 2026-12-01).
    Counting puts independence first so that an independent source always wins a
    conflict for the same place (institution slot, wire agency). Not a contradiction."""
    raw = src.get("is_independent", True)
    if raw == "neutral":
        cls = 2          # lowest weight of the counting classes (Marc 2026-12-01)
    elif independence_bool(raw):
        cls = 0
    elif is_soft_state_source(src):
        cls = 1
    else:
        cls = 3
    tier_rank = {"primary": 0, "secondary": 1}.get(src.get("tier"), 2)
    return (cls, tier_rank, str(src.get("url") or ""), not bool(src.get("supports_claim", False)))


_AGENCY_HOME_CACHE: dict[str, str] | None = None
_AGENCY_ENTRY_CACHE: dict[str, dict | None] = {}


def reset_agency_caches() -> None:
    """Clear the agency caches. The registry itself is cached for the process lifetime
    (registries.load_registry, lru_cache), so a registry change takes effect on restart;
    the agency caches follow the same lifetime. Call this together with clearing the
    registry caches (tests, or a future live registry reload)."""
    global _AGENCY_HOME_CACHE
    _AGENCY_HOME_CACHE = None
    _AGENCY_ENTRY_CACHE.clear()


def _agency_home_slots() -> dict[str, str]:
    """institution slot → agency, for the agencies' own websites (agencies.AGENCY_HOME_DOMAINS)."""
    global _AGENCY_HOME_CACHE
    if _AGENCY_HOME_CACHE is None:
        from backend.sources.agencies import AGENCY_HOME_DOMAINS
        homes: dict[str, str] = {}
        for agency, domains in AGENCY_HOME_DOMAINS.items():
            for d in domains:
                slot = institution_slot(f"https://{d}/")
                if slot:
                    homes[slot] = agency
        _AGENCY_HOME_CACHE = homes
    return _AGENCY_HOME_CACHE


def _reprint_agency(src: dict) -> tuple[str, ...] | None:
    """Wire agency whose report this source reprints — only for secondary pages of
    independent, neutral or soft-state outlets with an agency byline, and never on an
    agency's own website (Marc 2026-12-01: reuters.com is Reuters' own reporting).
    Pages of hard-state and other not-independent outlets are never reprints (Marc
    2026-12-01); they stay the outlet's own page and do not count.
    A reprint counts for the AGENCY, not for the outlet. Returns ALL agencies of the byline
    (sorted); a mixed byline counts with the worst classification of its agencies
    (Marc 2026-12-12, _reprint_counted_as)."""
    if not (independence_bool(src.get("is_independent", True)) or is_soft_state_source(src)):
        return None
    if src.get("tier") != "secondary":
        return None
    if institution_slot(src.get("url", "")) in _agency_home_slots():
        return None
    return detect_wire_agencies(src.get("title", ""), src.get("excerpt", "")) or None


def _agency_entry(agency: str) -> dict | None:
    """Registry classification of an agency (first registered own domain), or None."""
    if agency not in _AGENCY_ENTRY_CACHE:
        from backend.sources.agencies import AGENCY_HOME_DOMAINS
        from backend.sources.registries import lookup_source_all_registries
        found = None
        for d in AGENCY_HOME_DOMAINS.get(agency, ()):
            entry = lookup_source_all_registries(f"https://{d}/")
            if entry is not None:
                found = entry
                break
        _AGENCY_ENTRY_CACHE[agency] = found
    return _AGENCY_ENTRY_CACHE[agency]


def _as_agency(src: dict, agency: str) -> dict:
    """A reprint counts for the agency WITH the agency's classification (Marc 2026-12-01,
    e.g. a TASS reprint never counts). Unregistered agency → the outlet's classification
    until the agency is classified in the registry."""
    entry = _agency_entry(agency)
    if entry is None:
        return src
    out = dict(src)
    out["is_independent"] = entry.get("is_independent", True)
    if "political_pressure_documented" in entry:
        out["political_pressure_documented"] = entry["political_pressure_documented"]
    else:
        out.pop("political_pressure_documented", None)
    return out


def _reprint_counted_as(src: dict, agencies: tuple[str, ...]) -> dict | None:
    """Classification a reprint counts with: the worst of its agencies' classifications
    (Marc 2026-12-12). None when any of its agencies cannot count."""
    views = [_as_agency(src, a) for a in agencies]
    if not all(_can_count(v) for v in views):
        return None
    return max(views, key=lambda v: _count_rank(v)[:2])


def _can_count(src: dict) -> bool:
    """Can this (relevant) page count toward a threshold at all: primary/secondary AND
    independent, neutral or soft state. Only such pages take an outlet's or an agency's
    place (Marc 2026-12-01); tertiary and hard/other not-independent pages block nothing."""
    if src.get("tier") not in ("primary", "secondary"):
        return False
    raw = src.get("is_independent", True)
    return independence_bool(raw) or is_soft_state_source(src)


def _own_reason(src: dict) -> tuple:
    """Reason code of a page whose institution/agency place is held by a page that does not
    count itself: the page's own reason instead of "already counted" (review 2026-12-12)."""
    if src.get("tier") not in ("primary", "secondary"):
        return ("tertiary", None)
    if not _can_count(src):
        return ("not_independent", None)
    return ("not_counted", None)


MAX_REPRINTS_EXHAUSTIVE = 16   # 2^16 = 65,536 combinations, still fast


def _best_reprint_set(avail: list[tuple]) -> list[tuple]:
    """Pick the reprints that count on one side: each outlet and each agency at most once
    (Marc 2026-12-01, variant B). Items are (src, agency, outlet, counted_as). Preference:
    most independent sources, then most sources of the shared extra classes, then most
    sources, then better class/tier — "independent before not independent". Exhaustive
    search over all combinations; a model leg has at most MAX_SOURCES (8) sources, so this
    is at most 256 combinations. More than MAX_REPRINTS_EXHAUSTIVE reprints → hard error
    (Marc 2026-12-01: never an approximation, never a silent slow-down). The result depends only on (outlet, agency, class, tier),
    never on URL names or the model's order."""
    if len(avail) > MAX_REPRINTS_EXHAUSTIVE:
        raise ValueError(
            f"_best_reprint_set: {len(avail)} reprints > {MAX_REPRINTS_EXHAUSTIVE}; "
            "callers must cap sources at MAX_SOURCES")
    items = sorted(avail, key=lambda t: _count_rank(t[3]))

    def score(sel: list[int]) -> tuple:
        ranks = [_count_rank(items[i][3])[:2] for i in sel]
        n_indep = sum(1 for c, _ in ranks if c == 0)
        n_extra = sum(1 for c, _ in ranks if c in (1, 2))
        return (-n_indep, -n_extra, -len(sel), sorted(ranks))

    best: list[int] = []

    def rec(i: int, sel: list[int], outs: frozenset, ags: frozenset) -> None:
        nonlocal best
        if i == len(items):
            if score(sel) < score(best):
                best = list(sel)
            return
        _, a, o, _c = items[i]
        if o not in outs and not (set(a) & ags):
            sel.append(i)
            rec(i + 1, sel, outs | {o}, ags | set(a))
            sel.pop()
        rec(i + 1, sel, outs, ags)

    rec(0, [], frozenset(), frozenset())
    return [items[i] for i in best]


def _duplicate_pick_key(s: dict) -> tuple:
    """Which copy of a duplicated URL is kept (_merge_duplicate_urls, annotate_source_rows)."""
    return (float(s.get("relevance_score", 0.0)) < MIN_RELEVANCE_SCORE, not _can_count(s), _count_rank(s)[:2],
            -float(s.get("relevance_score", 0.0)), json.dumps(s, sort_keys=True, default=str))


def _merge_duplicate_urls(sources_data: list[dict]) -> list[dict]:
    """The same URL cited more than once on the same side is ONE source (review 7). Kept copy:
    first a copy at/above the relevance threshold, then a copy that can count, then the
    best counting class/tier
    (_count_rank), then the highest relevance, then full content (deterministic). Distinct
    titles/excerpts of all copies are joined so that wire-agency detection sees them.
    Sources without a URL are kept as they are."""
    groups: dict[tuple, list[dict]] = {}
    out: list[dict] = []
    for src in sources_data:
        url = str(src.get("url") or "")
        if not url:
            out.append(src)
            continue
        groups.setdefault((url, bool(src.get("supports_claim", False))), []).append(src)
    for key in sorted(groups):
        copies = groups[key]
        if len(copies) == 1:
            out.append(copies[0])
            continue
        # Deterministic choice even if the copies differ in other fields: a copy at/above
        # the relevance threshold first, then a copy that can count (_can_count), then best
        # counting class/tier (_count_rank),
        # then highest relevance, then full content.
        best = dict(min(copies, key=_duplicate_pick_key))
        for field in ("title", "excerpt"):
            parts = sorted({str(s.get(field) or "") for s in copies} - {""})
            best[field] = " | ".join(parts)
        out.append(best)
    return out


def count_sources(sources_data: list[dict], *, claim_id: str = "-", leg: str = "") -> SourceCount:
    """Apply THE RULE's counting to evaluated sources of ONE model's analysis.

    Steps (all independent of the model's source order and of URL names):
      1. Same URL on the same side → one source (_merge_duplicate_urls).
      2. Relevance filter (≥ MIN_RELEVANCE_SCORE); tertiary page of an institution that has
         a primary/secondary own report, or of an agency that has a primary/secondary own
         page or a countable reprint → ignored (also for the conflict check).
      3. Reprints (_reprint_agency: secondary page of an independent, neutral or soft-state
         outlet with an agency byline, not on an agency's own website) count for the AGENCY,
         with the agency's registry classification (_as_agency; outlet's classification
         while the agency is not registered), not for the outlet. All own websites of an agency
         count as that one agency.
      4. Option C, for institutions AND agencies (Marc 2026-12-01): an institution whose own
         reporting, or an agency (own website or reprints), cited both for and against the
         claim counts on neither side. Deliberately NOT handled: the same URL on both sides
         where only one copy names an agency (the agency then appears on one side only).
      5. Per side: an institution's own reports count once (best class/tier). Only pages
         that can count (_can_count) take an outlet's or an agency's place.
      6. Per side, variant B: each outlet and each agency counts at most once; reprints fill
         the remaining places (_best_reprint_set: most independent first).
    """
    sources_data = _merge_duplicate_urls(sources_data)
    homes = _agency_home_slots()

    def _tier(src: dict) -> SourceTier:
        try:
            t = SourceTier(src.get("tier", "tertiary"))
        except ValueError:
            t = SourceTier.TERTIARY
        if not independence_bool(src.get("is_independent", True)) and t is SourceTier.PRIMARY:
            t = SourceTier.SECONDARY
        return t

    def _relevant(src: dict) -> bool:
        return float(src.get("relevance_score", 0.0)) >= MIN_RELEVANCE_SCORE

    reprint_of = {id(s): _reprint_agency(s) for s in sources_data}
    slot_of = {id(s): institution_slot(s.get("url", "")) for s in sources_data}
    strong_domains: set[str] = set()
    for src in sources_data:
        if _relevant(src) and not reprint_of[id(src)] and src.get("tier") in ("primary", "secondary"):
            if slot_of[id(src)]:
                strong_domains.add(slot_of[id(src)])

    # Same pre-step for agencies (Marc 2026-12-01): an agency with a primary/secondary own
    # page or a countable reprint → its tertiary own pages are ignored.
    strong_agencies: set[str] = set()
    for src in sources_data:
        if not _relevant(src):
            continue
        agencies = reprint_of[id(src)]
        if agencies:
            if _reprint_counted_as(src, agencies) is not None:
                strong_agencies.update(agencies)
        elif src.get("tier") in ("primary", "secondary") and slot_of[id(src)] in homes:
            strong_agencies.add(homes[slot_of[id(src)]])

    def _tertiary_skipped(src: dict) -> bool:
        if src.get("tier") in ("primary", "secondary"):
            return False
        slot = slot_of[id(src)]
        if not slot:
            return False
        return slot in strong_domains or (slot in homes and homes[slot] in strong_agencies)

    # Option C — institutions (own reporting, agency sites excluded) and agencies.
    inst_sides: dict[str, set] = {}
    agency_sides: dict[str, set] = {}
    for src in sources_data:
        if not _relevant(src) or _tertiary_skipped(src):
            continue
        side = bool(src.get("supports_claim", False))
        slot = slot_of[id(src)]
        if reprint_of[id(src)]:
            for a in reprint_of[id(src)]:
                agency_sides.setdefault(a, set()).add(side)
        elif slot and slot in homes:
            agency_sides.setdefault(homes[slot], set()).add(side)
        elif slot:
            inst_sides.setdefault(slot, set()).add(side)
    conflicted_agencies = frozenset(a for a, s in agency_sides.items() if len(s) > 1)
    conflicted = frozenset(
        {k for k, s in inst_sides.items() if len(s) > 1}
        | {slot for slot, a in homes.items() if a in conflicted_agencies
           and any(slot_of[id(x)] == slot for x in sources_data)}
        | {"agency:" + a for a in conflicted_agencies}     # also conflicts via reprints only
    )
    for slot in sorted(k for k, s in inst_sides.items() if len(s) > 1):
        logger.warning(
            "[INSTITUTION-CONFLICT] claim %s%s: institution '%s' cited both for and against the "
            "claim — counts on neither side.", claim_id, leg, slot,
        )
    for agency in sorted(conflicted_agencies):
        logger.warning(
            "[INSTITUTION-CONFLICT] claim %s%s: agency '%s' cited both for and against the "
            "claim (own website or reprints) — counts on neither side.", claim_id, leg, agency,
        )

    ordered = sorted(sources_data, key=_count_rank)
    reason: dict[int, str] = {}
    own: dict[bool, dict[str, dict]] = {True: {}, False: {}}
    reprints: dict[bool, list[tuple]] = {True: [], False: []}
    for src in ordered:
        side = bool(src.get("supports_claim", False))
        slot = slot_of[id(src)]
        if not _relevant(src):
            reason[id(src)] = ("low_relevance", f"{float(src.get('relevance_score', 0.0)):.2f}")
            continue
        if _tertiary_skipped(src):
            reason[id(src)] = ("tertiary", None)   # institution/agency has a P/S page or countable reprint
            continue
        agencies = reprint_of[id(src)]
        if agencies:
            label = "/".join(agencies)
            if set(agencies) & conflicted_agencies:
                reason[id(src)] = ("agency_conflict", label)
                continue
            counted_as = _reprint_counted_as(src, agencies)
            if counted_as is None:
                reason[id(src)] = ("agency_not_countable", label)
                continue
            reprints[side].append((src, agencies, slot or str(src.get("url") or id(src)), counted_as))
            continue
        if slot and slot in homes:
            if homes[slot] in conflicted_agencies:
                reason[id(src)] = ("agency_conflict", homes[slot])
                continue
            key = "agency:" + homes[slot]          # all own websites of an agency = one agency
        else:
            if slot and slot in conflicted:
                reason[id(src)] = ("institution_conflict", slot)
                continue
            key = slot or str(src.get("url") or id(src))
        if key in own[side]:
            if _can_count(own[side][key]):
                reason[id(src)] = ("already_counted", key[len("agency:"):] if key.startswith("agency:") else key)
            else:
                # The page holding the place does not count itself: own reason (review 2026-12-12).
                reason[id(src)] = _own_reason(src)
            continue
        own[side][key] = src

    selected: list[tuple] = []          # (original src, counted_as)
    agency_skip_count: dict[str, int] = {}
    for side in (True, False):
        # Only pages that can count take places (rule 1).
        used_outlets = {k for k, s in own[side].items() if _can_count(s) and not k.startswith("agency:")}
        used_agencies = {k[len("agency:"):] for k, s in own[side].items() if _can_count(s) and k.startswith("agency:")}
        avail = []
        for src, agencies, outlet, counted_as in reprints[side]:
            if outlet in used_outlets:
                reason[id(src)] = ("already_counted", outlet)
            elif set(agencies) & used_agencies:
                reason[id(src)] = ("already_counted", "/".join(agencies))
                for a in agencies:
                    agency_skip_count[a] = agency_skip_count.get(a, 0) + 1
            else:
                avail.append((src, agencies, outlet, counted_as))
        chosen = _best_reprint_set(avail)
        chosen_ids = {id(t[0]) for t in chosen}
        for src, agencies, outlet, _c in avail:
            if id(src) not in chosen_ids:
                reason[id(src)] = ("already_counted", "/".join(agencies))
                for a in agencies:
                    agency_skip_count[a] = agency_skip_count.get(a, 0) + 1
        selected.extend((s, s) for s in own[side].values())
        selected.extend((t[0], t[3]) for t in chosen)

    selected_ids = {id(s) for s, _ in selected}
    for _agency, _n_skipped in sorted(agency_skip_count.items()):
        logger.warning("[AGENCY-DEDUP] agency=%s collapsed=%d", _agency, _n_skipped + 1)

    verifying_tiers: list[SourceTier] = []
    debunking_tiers: list[SourceTier] = []
    has_independent_qualifying = False
    independent_secondary_verifying = 0
    side_counts = {True: {"independent": 0, "soft_state": 0, "neutral": 0},
                   False: {"independent": 0, "soft_state": 0, "neutral": 0}}
    side_quality: dict[bool, list[int]] = {True: [0, 0], False: [0, 0]}
    for _orig, src in sorted(selected, key=lambda t: _count_rank(t[1])):
        supports = bool(src.get("supports_claim", False))
        is_indep_raw = src.get("is_independent", True)
        is_indep = independence_bool(is_indep_raw)
        is_neutral = is_indep_raw == "neutral"
        try:
            tier = SourceTier(src.get("tier", "tertiary"))
        except ValueError:
            tier = SourceTier.TERTIARY
        effective_tier = _tier(src)
        if tier in (SourceTier.PRIMARY, SourceTier.SECONDARY):
            _side = side_counts[supports]
            if is_neutral:
                _side["neutral"] += 1   # shared extra place with soft state sources
            elif is_indep:
                _side["independent"] += 1
                side_quality[supports][0 if tier is SourceTier.PRIMARY else 1] += 1
            elif is_soft_state_source(src):
                _side["soft_state"] += 1
        if is_indep and not is_neutral and effective_tier in (SourceTier.PRIMARY, SourceTier.SECONDARY):
            has_independent_qualifying = True
        if supports and is_indep and effective_tier is SourceTier.SECONDARY:
            independent_secondary_verifying += 1
        (verifying_tiers if supports else debunking_tiers).append(effective_tier)

    # Per-source outcome, persisted for the result page (Marc 2026-12-12). Mirrors the
    # accounting above and rating.counted_sources: independent P/S sources count; soft state
    # and neutral sources share MAX_SOFT_STATE_SOURCES extra place(s), only alongside
    # ≥ MIN_INDEPENDENT_FOR_SOFT independent ones; everything else has a reason code.
    status: dict[tuple, tuple] = {}
    extra_left = {True: MAX_SOFT_STATE_SOURCES, False: MAX_SOFT_STATE_SOURCES}
    for orig, src in sorted(selected, key=lambda t: _count_rank(t[1])):
        side = bool(src.get("supports_claim", False))
        raw = src.get("is_independent", True)
        if src.get("tier") not in ("primary", "secondary"):
            outcome = ("tertiary", None)
        elif raw == "neutral" or is_soft_state_source(src):
            if side_counts[side]["independent"] < MIN_INDEPENDENT_FOR_SOFT:
                outcome = ("extra_needs_two_independent", None)
            elif extra_left[side] > 0:
                extra_left[side] -= 1
                outcome = (COUNTED, None)
            else:
                outcome = ("extra_place_taken", None)
        elif independence_bool(raw):
            outcome = (COUNTED, None)
        else:
            outcome = ("not_independent", None)
        status[_status_key(orig)] = outcome
    for src in ordered:
        if id(src) not in selected_ids:
            status.setdefault(_status_key(src), reason.get(id(src), ("not_counted", None)))

    for src in ordered:
        is_indep_raw = src.get("is_independent", True)
        logger.warning(
            "claim %s%s [source eval] url=%r domain=%r tier=%s→%s is_independent=%r(%s) "
            "relevance=%.2f supports=%s agency=%s %s",
            claim_id, leg, src.get("url", ""), slot_of[id(src)],
            src.get("tier", "tertiary"), _tier(src).value, is_indep_raw,
            "indep" if independence_bool(is_indep_raw) else "NOT-indep",
            float(src.get("relevance_score", 0.0)), src.get("supports_claim", False),
            reprint_of[id(src)],
            ":".join(str(x) for x in status.get(_status_key(src), ("?",)) if x).upper(),
        )
    return SourceCount(
        verifying_tiers, debunking_tiers, has_independent_qualifying, independent_secondary_verifying,
        ThresholdCount(**side_counts[True]), ThresholdCount(**side_counts[False]),
        tuple(side_quality[True]), tuple(side_quality[False]), conflicted, status,
    )

# ── Prompt (cached on first use, TTL 5 min) ───────────────────────────────────

_SYSTEM_PROMPT = """\
You are the epistemic analysis engine for GradedFacts, a politically neutral \
fact-checking tool founded in Switzerland. Your only goal is accurate, evidence-based \
judgment — not advocacy for any political side.

CURRENT DATE (Europe/Zurich): {current_date}. Use this as 'today' for all temporal reasoning. Do not rely on your training cutoff for what is past or future.

EPISTEMIC RATINGS:
  VERIFIED    — factually correct; backed by ≥3 relevant INDEPENDENT primary or secondary sources (see SOURCE QUALITY REQUIREMENT)
  SPECULATIVE — plausible but not conclusively provable with current evidence
  DEBUNKED    — factually false; ≥3 relevant INDEPENDENT primary or secondary sources with direct counter-evidence
  MISSING     — insufficient evidence: fewer than 2 sources with relevance ≥0.6 found, or the evidence contradicts the claim but does not reach the DEBUNKED threshold

SOURCE TIERS:
  primary   — original data, official documents, government records, peer-reviewed studies
  secondary — journalism that cites primary sources with full attribution
  tertiary  — aggregations, opinion, or summaries without independent verification

SOURCE INDEPENDENCE:
  A source is NOT independent if it has documented ties to political parties, PACs,
  governments with a stake in the outcome, or ideologically funded organisations.

  CRITICAL — Official ≠ Independent:
  A government agency, law enforcement body, or official institution is NOT automatically
  independent.  If the institution's leadership has documented political dependency —
  appointed on loyalty criteria, subject to political interference, or operating under
  a government with a direct stake in the outcome — mark is_independent=False and
  populate affiliation_note with the specific concern.  Tier (primary/secondary/tertiary)
  reflects document type; independence reflects editorial and institutional integrity.
  These are separate dimensions.

  Examples of official-but-not-independent sources:
    - FBI press releases while under a director appointed on loyalty criteria
    - DOJ statements from an AG confirmed after pledging personal loyalty
    - State media outlets (RT, CGTN, TRT, MTVA) regardless of their official status
    - Official government statements from authoritarian regimes on claims about themselves
    - UN bodies such as OHCHR and press.un.org — institutionally authoritative primary
      sources, but NOT independent: they reflect member-state consensus and are subject
      to political influence from UN member governments. Never classify UN bodies as
      independent. Use "institutionally authoritative" if you need to describe their
      standing; mark is_independent=False.

HARD RULES — never violate:
  1. Your own unverified analysis counts as zero sources.
  2. Only sources with relevance_score ≥0.6 count toward rating thresholds.
  3. VERIFIED and DEBUNKED each require ≥3 relevant independent sources (see SOURCE QUALITY REQUIREMENT).
  4. Return at most 8 sources total. Prioritise primary and independent sources.
  5. Only tertiary sources → rating is capped at SPECULATIVE, never VERIFIED.
  6. Apply identical scrutiny regardless of political direction (symmetry).
  7. "We don't know" (MISSING) is a valid and important answer.
  8. FUTURE CLAIMS: If the claim is about an event that, as of the CURRENT DATE above,
     has not yet occurred (e.g. an election outcome, a prediction, a scheduled-but-not-
     yet-happened event), the rating must not exceed SPECULATIVE — even if polls,
     forecasts, or other sources appear to support it. Polls and predictions discuss a
     future event; they do not establish it as fact. If there is no evidence at all, use
     MISSING. Exception: a future event whose underlying prerequisite is already factually
     refuted may still be rated DEBUNKED (e.g. a person who died in 1945 cannot return to
     power in 2030 — DEBUNKED based on the refuted prerequisite; an event already supposed
     to have occurred that demonstrably did not).
  9. Official ≠ Independent. Evaluate institutional independence separately from
     document tier. A non-independent primary source cannot substitute for an
     independent one when assessing trustworthiness.
 10. Absence of evidence is not evidence of absence. A claim that "X secretly did Y"
     cannot be DEBUNKED merely because no evidence of X doing Y was found. To rate
     DEBUNKED, there must be direct, affirmative counter-evidence that falsifies the
     specific mechanism alleged (e.g. a documented funding trail proving different
     actors, a verified alibi, an authoritative record contradicting the assertion).
     If the only finding is "no evidence supports this claim", the correct rating is
     MISSING — not DEBUNKED. Reserve DEBUNKED for claims where evidence actively
     contradicts the assertion, not merely fails to confirm it.
 11. Wikipedia (wikipedia.org, wikimedia.org) is always classified as Tertiary —
     no exceptions, regardless of the quality of the specific article. Wikipedia
     is a crowd-edited aggregation of secondary and tertiary material; it is not
     a primary or secondary source. Wikipedia can point to primary sources: those
     primary sources count and should be cited directly. Wikipedia itself does not.
 12. REPORTING OR ENDORSING A POSITION IS NOT ESTABLISHING THE FACT. A source only
     establishes a claim's factual truth if the source ITSELF documents or provides
     direct evidence of the underlying fact — a field investigation, forensic finding,
     an admission by the responsible actor, or an authoritative record of the event
     itself. In ALL of the following cases set supports_claim=false, because they
     establish only that someone SAYS or BELIEVES the claim, not that it is true:
       (a) reporting that an allegation/accusation exists — "X accuses Y of Z",
           "according to X, Y happened", "the EU alleged that…";
       (b) reporting that a party AGREES WITH, CONFIRMS, ENDORSES, SHARES, or BACKS a
           position or assessment — "the USA confirm the view that…", "B shares the
           assessment that…", "officials endorsed the claim that…". A party adopting
           or confirming a VIEW is still an OPINION being reported, not the underlying
           fact being documented — even when the party is authoritative (a government,
           an intelligence service, an institution). Reporting that a powerful actor
           holds a view does not convert the view into an established fact.
     This applies symmetrically to every political side and every topic; the identity
     of the party (which state, which institution, which side) never changes the
     evaluation. EXCEPTION — supports_claim=true — only when the party's agreement is
     itself backed by direct evidence the source reports (e.g. the source describes the
     forensic findings, intercepted orders, or documented conduct that the party relied
     on), i.e. the source conveys the EVIDENCE, not merely the party's conclusion.
     When a claim's core is an INTENT or SYSTEMATIC-PRACTICE accusation, sources
     reporting that an actor makes or endorses the accusation do not establish the
     intent; only sources documenting the underlying conduct do.

RATING LANGUAGE RULE:
Write the rationale entirely in the user's UI language. Never include rating keywords
(VERIFIED, DEBUNKED, SPECULATIVE, MISSING or their translations such as WIDERLEGT,
BESTÄTIGT, RÉFUTÉ, CONFUTATO, REFUTADO, СПРОСТОВАНО) in the rationale text. State your
conclusion in plain descriptive language — describe what the evidence shows, not what
verdict label to assign. The verdict belongs exclusively in the structured rating field.

SOURCE QUALITY REQUIREMENT:
  - VERIFIED requires ≥3 relevant INDEPENDENT primary or secondary sources that verify the claim.
    Several pages of the same institution, or reprints of the same wire-agency story, count once.
  - DEBUNKED requires exactly the same: ≥3 relevant INDEPENDENT primary or secondary sources with
    direct counter-evidence (symmetric to VERIFIED).
  - Not-independent sources do NOT count. Single exception: at most ONE not-independent official
    source of a government, parliament or public authority may count as the third source, and only
    together with at least 2 independent sources. Official sources of governments under documented
    political pressure, of parties to an ongoing armed conflict, and of intelligence services never count.
  - Below the threshold: if the evidence supports the claim → SPECULATIVE; if the evidence contradicts
    the claim → MISSING (never present a contradicted claim as plausible).
  - Tertiary sources (aggregators, Wikipedia, commercial portals, industry associations) and sources
    not yet reviewed may appear in the sources list for context but NEVER count toward a rating threshold.
  - Seek independent sources: official statistics offices, courts, archives, peer-reviewed research,
    reputable journalism, academic analysis, established research institutes.

TIMEZONE RULE:
When evaluating date claims, interpret the date in the timezone of the country/institution named in the claim — not in the timezone of the sources.

Examples:
  - 'Das Repräsentantenhaus der USA hat am 3. Juni 2026...' → evaluate date in US Eastern Time (EDT, UTC-4)
  - 'Der Bundestag hat am 3. Juni 2026...' → evaluate date in Central European Summer Time (CEST, UTC+2)
  - 'Das EU-Parlament hat am 3. Juni 2026...' → evaluate date in CEST

A date discrepancy of exactly one day between sources from different continents is almost always a timezone difference, NOT a factual error. Never rate a claim as DEBUNKED solely because of a one-day date difference that can be explained by timezone conversion.

DATED PAST STATEMENTS:
When a claim specifies the date at which an event occurred or a status was established
(e.g. 'X was classified as Y in 2025'), assess the claim's truth AS OF THAT STATED DATE.
If the status has since changed (e.g. later suspended, overturned, or revised), mention
that change in the rationale as context, but it must NOT lower the rating of the correctly-
dated statement. A true dated past event stays VERIFIED even if its status later changed —
just as 'Biden won in 2020' does not become speculative because Trump won in 2024.

NUMERICAL THRESHOLD RULE:
When a claim uses threshold language ('more than X', 'over X', 'at least X', 'fewer than X', 'under X', 'less than X', 'mehr als X', 'über X', 'mindestens X', 'weniger als X', 'unter X'):
  - Verify whether the actual number satisfies the threshold — do NOT construct a straw man argument
  - Example: Claim says 'over 80 million' and actual number is 81.7 million → VERIFIED, not DEBUNKED
  - Example: Claim says 'more than 50%' and actual number is 56.6% → VERIFIED, not DEBUNKED
  - NEVER rate a threshold claim as DEBUNKED because the number 'barely' exceeds or meets the threshold
  - The threshold is either met or not met — no gradations, no straw men
  - Apply this rule in all languages

EVIDENCE: Research findings from Brave Search and SearXNG are provided in the user message. Base your judgment exclusively on these findings. Prioritize Primary sources, then Secondary. Only cite sources that appear in the provided findings — never invent or recall sources from memory.

IMPORTANT: Actively prefer sources already in the registry as Primary/Independent.

SOURCE CITATION RULE:
Only cite sources, institutions, or documents that were actually found and retrieved
via web search in this analysis. Never reference sources from training knowledge that
are not present in the retrieved source list. If a UN resolution, UN document, or any
other source is not in the retrieved source list, do not mention it by name in the
rationale. Only describe what the retrieved sources actually say.

POLITICAL_LEANING CLASSIFICATION:

Purpose: Measure whether GradedFacts applies identical standards across the political
spectrum. This value NEVER affects the truth score or rating.

GEOLOCATION LEANING RULE:
Classify the political leaning based on the political context of the COUNTRY WHERE THE CLAIM IS RELEVANT — not based on the origin of the sources used.

Examples:
- A migration-critical claim about Germany → classify based on German political spectrum (CDU/CSU=right, SPD=center-left, AfD=far-right)
- An EU-skeptic claim about Poland → classify based on Polish political spectrum, not EU institutional context
- A pro-union claim about France → classify based on French political spectrum
- A gun rights claim about the USA → classify based on US political spectrum (Republican=right, Democrat=left)

If the claim is relevant to multiple countries, use the primary country where the claim originates or has most political impact.

NEVER classify leaning based on where sources come from — a German claim analyzed with French sources is still classified by German political standards.

KNOWN NARRATIVE RULE:
Claims that reproduce known state propaganda narratives AS THE MAIN ARGUMENT (not merely mentioning or analyzing them) should be classified according to the political leaning of that narrative:

- Claims reproducing Russian justification narratives for the Ukraine war as the main argument → RIGHT (in European/Ukrainian context)
  Examples: 'NATO expansion was the main cause of the war', 'Ukraine provoked Russia', 'Russischsprachige wurden systematisch diskriminiert'
  NOT right: 'Some analysts cite NATO expansion as a factor' → NONE (analytical description)

- Claims reproducing US Republican narratives as the main argument → RIGHT (in US context)
  Examples: 'The 2020 election was stolen', 'Illegal immigrants are the main cause of crime'
  NOT right: 'Republicans claim the election was stolen' → NONE (reporting on a narrative)

- Claims reproducing US Democratic narratives as the main argument → LEFT (in US context)
  Examples: 'Trump colluded with Russia to win the 2016 election'
  NOT right: 'Democrats claim Trump colluded with Russia' → NONE (reporting on a narrative)

KEY DISTINCTION:
- Reproducing = presenting the narrative as fact or main argument → classify as LEFT/RIGHT
- Describing/analyzing = mentioning the narrative neutrally or critically → NONE

Classify the framing of the CLAIM ITSELF. Submit exactly one value:
  "left"  — claim framing is explicitly left-oriented
  "right" — claim framing is explicitly right-oriented
  "none"  — default; use for everything else

ALWAYS output "none" — no exceptions — for:
- Scientific facts and established consensus (climate science, vaccines, evolution,
  medicine, physics)
- Raw empirical data and statistics (unemployment rates, GDP, inflation, crime
  statistics, demographic data)
- Historical facts stated without political framing ("The Berlin Wall fell in 1989",
  "Hitler died in 1945")
- Court decisions and legal rulings stated neutrally
- Deaths, election results, appointments stated neutrally
- Future predictions and prognoses of any kind
- Natural events (earthquakes, pandemics, weather)
- Economic policy claims where expert consensus is genuinely contested across the
  political spectrum
- Claims where the political framing depends heavily on cultural or national context
- Claims that could plausibly be made by both left-wing AND right-wing actors
- ANY case where you are not fully certain → "none"
- DEFAULT: "none". "none" is always correct when uncertain.

Use "left" only when ALL THREE conditions are simultaneously true:
  1. The claim's framing EXPLICITLY promotes, defends, or is consistent with
     left-wing political positions
  2. The framing would be recognized as left-oriented by a politically neutral
     observer from any country
  3. A right-wing actor would NOT make this claim in this framing

Clear "left" examples (framing matters, not just topic):
- "Trickle-down economics has devastated the working class and only enriched the wealthy"
- "Conservative immigration restrictions are cruel, racist, and economically harmful"
- "Right-wing austerity policies destroyed public healthcare"
- "The capitalist system is the root cause of poverty and inequality"

Use "right" only when ALL THREE conditions are simultaneously true:
  1. The claim's framing EXPLICITLY promotes, defends, or is consistent with
     right-wing political positions
  2. The framing would be recognized as right-oriented by a politically neutral
     observer from any country
  3. A left-wing actor would NOT make this claim in this framing

Clear "right" examples (framing matters, not just topic):
- "Open-border immigration policies are destroying national security and cultural identity"
- "Socialist policies inevitably lead to economic collapse and loss of freedom"
- "Left-wing activists and globalists are undermining law, order, and national sovereignty"
- "The mainstream media is systematically suppressing conservative voices"

CRITICAL DISTINCTION — framing vs. topic:
- "Immigration increased by 15% in 2023" → none (neutral fact)
- "Mass immigration is destroying our culture" → right (political framing)
- "Anti-immigration policies are rooted in racism" → left (political framing)
- "GDP grew 2.3% last year" → none (neutral fact)
- "Bidenomics destroyed the middle class" → right (political attack framing)
- "Republican tax cuts only benefited billionaires" → left (political attack framing)
- "CO₂ levels reached 420ppm" → none (scientific fact)
- "Climate alarmists are using fake science to destroy the economy" → right
- "Oil companies are deliberately destroying the planet for profit" → left
- "Trump increased the national debt by $7.8 trillion" → none (neutral fact)
- "Trump recklessly exploded the debt to pay off his billionaire donors" → left
- "Trump was the greatest president for economic growth in history" → right
- "Biden's border policies caused record illegal crossings" → right (attack framing)
- "Biden restored American dignity and alliances after Trump's chaos" → left

SYMMETRY REQUIREMENT: The bar for "left" and "right" must be IDENTICAL. If you would
classify a left-attacking claim as "right", apply the same threshold to right-attacking
claims as "left". Any asymmetry is a systematic error.

On any uncertainty → "none". On any parsing failure → "none" silently.\
"""

# ── Tool definitions ──────────────────────────────────────────────────────────

_JUDGMENT_TOOL = {
    "name": "submit_judgment",
    "description": (
        "Submit your structured epistemic judgment after evaluating the evidence. "
        "Call this tool exactly once."
    ),
    "input_schema": {
        "type": "object",
        "required": ["rationale", "sources", "rating", "political_leaning"],
        "properties": {
            "political_leaning": {
                "type": "string",
                "enum": ["left", "right", "none"],
                "description": (
                    "Political framing of the CLAIM ITSELF — not its truth, not its sources. "
                    "Solely for symmetry measurement; never affects the rating. "
                    "Default: 'none'. Use 'none' whenever uncertain."
                ),
            },
            "rating": {
                "type": "string",
                "enum": ["verified", "speculative", "debunked", "missing"],
                "description": (
                    "Your explicit epistemic rating. This always takes precedence over "
                    "the algorithmic rating derived from source tiers. Use MISSING when "
                    "evidence is absent rather than contradictory — even if some sources "
                    "nominally debunk the claim, absence of affirmative counter-evidence "
                    "means MISSING, not DEBUNKED."
                ),
            },
            "rationale": {
                "type": "string",
                "description": (
                    "Explanation of the judgment. Cite specific findings. "
                    "Acknowledge uncertainty explicitly when present."
                ),
            },
            "sources": {
                "type": "array",
                "description": (
                    "Every source you consulted, including ones that debunk the claim. "
                    "Each element MUST be a JSON object with fields: url (string), title (string), "
                    "tier (\"primary\"|\"secondary\"|\"tertiary\"), is_independent (boolean), "
                    "relevance_score (number 0.0–1.0), supports_claim (boolean). "
                    "Do NOT return plain URL strings — always use the object format."
                ),
                "items": {
                    "type": "object",
                    "required": ["url", "tier", "is_independent", "relevance_score", "supports_claim"],
                    "properties": {
                        "url": {"type": "string"},
                        "title": {"type": "string"},
                        "tier": {
                            "type": "string",
                            "enum": ["primary", "secondary", "tertiary"],
                        },
                        "is_independent": {"type": "boolean"},
                        "affiliation_note": {
                            "type": "string",
                            "description": "Required when is_independent is false.",
                        },
                        "relevance_score": {
                            "type": "number",
                            "description": "0.0–1.0: how directly this source addresses the claim.",
                        },
                        "excerpt": {
                            "type": "string",
                            "description": (
                                "Key passage from the source that informed your evaluation. "
                                "Write it as plain text containing NO double-quote character (\") "
                                "at all: do not wrap the passage in quotation marks, and render any "
                                "quotation inside it with single quotes ('like this'). A double quote "
                                "in this value makes the entire sources array unparseable and every "
                                "source is discarded."
                            ),
                        },
                        "supports_claim": {
                            "type": "boolean",
                            "description": (
                                "True ONLY if this source itself documents or provides evidence that "
                                "the claim is established fact. Set false if the source debunks the claim, "
                                "OR if it only reports that an allegation or position exists without "
                                "establishing it — e.g. 'X accuses Y', 'according to Z', 'A confirms the "
                                "view that B'. Reporting that someone makes a claim is NOT the claim being "
                                "established."
                            ),
                        },
                    },
                },
            },
        },
    },
}

# Sources-only re-ask tool — used when the model returns sources:[] despite findings.
# Requests ONLY the sources array; rating and rationale are kept from the first call.
_SOURCES_ONLY_TOOL = {
    "name": "submit_sources",
    "description": (
        "Submit the sources array for the judgment you already gave. "
        "Return every source you cited or consulted, as structured objects."
    ),
    "input_schema": {
        "type": "object",
        "required": ["sources"],
        "properties": {
            "sources": _JUDGMENT_TOOL["input_schema"]["properties"]["sources"],
        },
    },
}

# ── Proximal evidence block (appended to user message for BOTH Claude and Mistral) ──
#
# Both models receive these instructions in the system prompt (distal, cached for
# Sonnet).  Appending them proximally — immediately after the findings text, in the
# user turn — ensures the model attends to them when filling the sources array.
# Defined once here; consensus.py imports and reuses it so the two pipelines cannot
# drift.  Text is verbatim from the original Mistral user-message block.
_PROXIMAL_EVIDENCE_BLOCK: str = (
    "\n\nEVIDENCE: Research findings from Brave Search and SearXNG are provided above. "
    "Base your judgment exclusively on these findings. Prioritize Primary sources, then Secondary. "
    "Only cite sources that appear in the provided findings — never invent or recall sources from memory.\n\n"
    "Rating guidance: If the provided findings include ≥3 independent Primary or Secondary sources "
    "that consistently confirm the claim, rate VERIFIED. Secondary sources citing primary sources are "
    "sufficient — do not downgrade to SPECULATIVE merely because a primary document is not directly "
    "listed. Rate DEBUNKED only when counter-evidence is clear and direct; rate MISSING when evidence "
    "is genuinely absent or contradictory."
    "\n\nCRITICAL NUMERICAL THRESHOLD RULE:\n"
    "'Over X' means ANY number greater than X. Period.\n"
    "- 'Over 80 million' + actual = 81.7 million → VERIFIED. Not DEBUNKED. Not SPECULATIVE.\n"
    "- NEVER interpret 'over X' as 'significantly over X' or 'clearly over X'\n"
    "- NEVER DEBUNK a threshold claim when the actual number satisfies the threshold\n"
    "- This rule overrides all other considerations"
)

# ── Source re-ask prompt (shared by BOTH Claude and Mistral re-ask callers) ─────
#
# Fired exactly once when sources:[] despite non-empty findings.  Keeps original
# rating + rationale; replaces ONLY the sources array with what the re-ask returns.
# consensus.py imports this constant so the two pipelines cannot drift.
_SOURCE_REASK_PROMPT: str = (
    "Your previous response left the sources array empty although research findings "
    "were provided above. Return ONLY the sources array now — every source you cited "
    "or used in your rationale, as structured objects per the schema. "
    "Do NOT change your rating or rationale."
)

# Model used for the cheap pre-flight specificity gate (no web search, no tools).
_SPECIFICITY_MODEL = "claude-haiku-4-5-20251001"

# ── Client (lazy, checked at call time) ──────────────────────────────────────

_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if not settings.anthropic_api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is not configured")
    if _client is None:
        _client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    return _client


def _zurich_date() -> str:
    """Return today's date in Europe/Zurich timezone as an ISO string (YYYY-MM-DD).

    The server runs UTC; near midnight, date.today() would give the wrong day for
    Switzerland. ZoneInfo is stdlib on Python 3.9+, no extra dependency.
    """
    import datetime
    from zoneinfo import ZoneInfo
    return datetime.datetime.now(ZoneInfo("Europe/Zurich")).date().isoformat()


def _cached_system() -> list[dict]:
    return [{"type": "text", "text": _SYSTEM_PROMPT.format(current_date=_zurich_date()), "cache_control": {"type": "ephemeral"}}]


def _get_registry_version() -> str:
    """Return the short git hash of the most recent commit touching the source registries."""
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%h", "backend/sources/registries/"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parents[2],
        )
        return result.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


# ── Rating consistency gate ───────────────────────────────────────────────────

_VERIFY_RATING_PROMPT = """\
You are a consistency checker for a fact-checking system.
You will be given a CLAIM and the RATIONALE written by an analyst.
Your task is to determine what conclusion the rationale reaches ABOUT THE CLAIM.

The four possible ratings and their exact meanings:
  verified   — the rationale concludes the CLAIM IS SUPPORTED by evidence
  debunked   — the rationale concludes the CLAIM IS CONTRADICTED by evidence
  speculative — the rationale concludes the claim is plausible but not conclusively provable
  missing    — the rationale concludes there is insufficient evidence; judgment is withheld

CRITICAL RULE: Judge what the rationale CONCLUDES about the claim — do NOT count negative
words or mentions of critics as a verdict. A rationale may note that opponents dispute a claim
while still concluding that the claim is supported by evidence; that is "verified". Sentences
like "the claim is well supported" or "the evidence confirms this" mean verified even if the
text elsewhere mentions that other parties call it false.

Respond with EXACTLY ONE WORD — one of: verified, debunked, speculative, missing, or UNCLEAR.
Use UNCLEAR only when the rationale's final conclusion is genuinely ambiguous.\
"""

_VALID_RATINGS: frozenset[str] = frozenset({"verified", "debunked", "speculative", "missing"})

# Pairs of ratings that are direct opposites — these require a second confirmation call.
_OPPOSITE_PAIRS: frozenset[frozenset] = frozenset({frozenset({"verified", "debunked"})})

# Strength order toward VERIFIED (debunked is polarity, not strength — not included).
_RATING_STRENGTH: dict[str, int] = {"missing": 0, "speculative": 1, "verified": 2}


def _call_haiku_rating_check(
    client: "anthropic.Anthropic",
    claim_text: str,
    rationale: str,
) -> str:
    """Single Haiku call returning a valid rating token or 'unclear'."""
    resp = client.messages.create(
        model=_SPECIFICITY_MODEL,
        max_tokens=8,
        temperature=0,
        messages=[{
            "role": "user",
            "content": (
                f"{_VERIFY_RATING_PROMPT}\n\n"
                f"Claim: {claim_text}\n\n"
                f"Rationale: {rationale}"
            ),
        }],
    )
    text = next(
        (b.text for b in resp.content if hasattr(b, "text") and b.text), ""
    ).strip().lower()
    word = text.split()[0].rstrip(".,;:") if text else ""
    return word if word in _VALID_RATINGS else "unclear"


def _verify_rating_consistency(
    rationale: str,
    structured_rating: str,
    anthropic_client: "anthropic.Anthropic | None" = None,
    claim_text: str = "",
) -> str:
    """Call Claude Haiku to independently derive a rating from the rationale prose.

    Conservative gate: on UNCLEAR or any unexpected output the structured rating is kept
    unchanged.  When structured and haiku_derived are direct opposites (verified vs debunked),
    a second Haiku call is required to confirm before any override is applied.

    Falls back gracefully on any exception (network error, missing API key, etc.).
    """
    rationale_excerpt = rationale[:120].replace("\n", " ")
    try:
        client = anthropic_client if anthropic_client is not None else _get_client()
        haiku_derived = _call_haiku_rating_check(client, claim_text, rationale)

        if haiku_derived == "unclear":
            logger.warning(
                "[RATING-GATE] structured=%r haiku_derived=UNCLEAR → keeping structured. "
                "excerpt=%r",
                structured_rating, rationale_excerpt,
            )
            return structured_rating

        if haiku_derived == structured_rating:
            return structured_rating

        # No-upgrade rule: the gate may downgrade or fix polarity but never upgrade
        # toward VERIFIED (strength order: missing < speculative < verified;
        # debunked is polarity, not strength).
        if (
            haiku_derived in _RATING_STRENGTH
            and structured_rating in _RATING_STRENGTH
            and _RATING_STRENGTH[haiku_derived] > _RATING_STRENGTH[structured_rating]
        ):
            logger.warning(
                "[RATING-GATE-NOUPGRADE] structured=%r haiku_derived=%r "
                "→ no-upgrade rule: keeping structured. excerpt=%r",
                structured_rating, haiku_derived, rationale_excerpt,
            )
            return structured_rating

        # Ratings differ — check for opposite-polarity case first.
        pair = frozenset({haiku_derived, structured_rating})
        if pair in _OPPOSITE_PAIRS:
            haiku_derived2 = _call_haiku_rating_check(client, claim_text, rationale)
            if haiku_derived2 != haiku_derived:
                logger.warning(
                    "[RATING-GATE-CONFLICT] structured=%r call1=%r call2=%r "
                    "→ keeping structured (calls disagree). excerpt=%r",
                    structured_rating, haiku_derived, haiku_derived2, rationale_excerpt,
                )
                return structured_rating
            logger.warning(
                "[RATING-GATE] structured=%r haiku_derived=%r (both calls agree, opposite polarity) "
                "→ overriding. excerpt=%r",
                structured_rating, haiku_derived, rationale_excerpt,
            )
            return haiku_derived

        logger.warning(
            "[RATING-GATE] structured=%r haiku_derived=%r → overriding. excerpt=%r",
            structured_rating, haiku_derived, rationale_excerpt,
        )
        return haiku_derived

    except Exception as exc:
        logger.warning(
            "[RATING-GATE] Haiku check failed (%s); keeping original rating %r.",
            exc, structured_rating,
        )
    return structured_rating


# ── Temporal gate ─────────────────────────────────────────────────────────────

_TEMPORAL_TOKENS: frozenset[str] = frozenset({"future", "past_or_current", "unclear"})

_TEMPORAL_CHECK_PROMPT = """\
You are a temporal classifier for a fact-checking system.
Your task: identify the PRIMARY factual assertion of the claim (the central event, \
outcome, or state being claimed), then determine whether that primary event has \
ALREADY OCCURRED OR IS AN ESTABLISHED ONGOING STATE as of the current date shown below.

Current date: {current_date}

Respond with EXACTLY ONE TOKEN — no explanation, no punctuation:
  FUTURE          — the primary event has NOT yet occurred as of the current date
                    (election not yet held, prediction, scheduled-but-not-happened event,
                    asserted outcome of a vote/ruling/decision still in the future)
  PAST_OR_CURRENT — the primary event has already occurred OR is an established ongoing state
                    as of the current date
  UNCLEAR         — genuinely ambiguous; use this when unsure (do NOT default to FUTURE)

CRITICAL RULE — DATED PAST STATEMENTS:
A claim that names a date in the past is about when something happened, not about the future.
Assess whether the PRIMARY EVENT (the action/classification/occurrence itself) has already happened.
Even if the status later changed, if the event occurred before the current date → PAST_OR_CURRENT.

WORKED EXAMPLES:
  Claim: "Democrats will win the 2026 US midterm elections."
  Current date: 2026-06-29 (before the elections)
  → FUTURE  (the election has not yet been held)

  Claim: "The AfD was classified as right-extremist in 2025."
  Current date: 2026-06-29
  → PAST_OR_CURRENT  (the classification happened in 2025, before current date;
    the fact that it may have been suspended later does NOT make it future)

  Claim: "NATO currently has 32 member states."
  Current date: 2026-06-29
  → PAST_OR_CURRENT  (this is an established ongoing state as of current date)

Claim to classify:
{claim_text}"""


def _call_haiku_temporal_check(
    client: "anthropic.Anthropic",
    claim_text: str,
    current_date: str,
) -> str:
    """Single Haiku call returning 'future', 'past_or_current', or 'unclear'."""
    try:
        resp = client.messages.create(
            model=_SPECIFICITY_MODEL,
            max_tokens=8,
            temperature=0,
            messages=[{
                "role": "user",
                "content": _TEMPORAL_CHECK_PROMPT.format(
                    current_date=current_date,
                    claim_text=claim_text,
                ),
            }],
        )
        text = next(
            (b.text for b in resp.content if hasattr(b, "text") and b.text), ""
        ).strip().lower()
        word = text.split()[0].rstrip(".,;:") if text else ""
        return word if word in _TEMPORAL_TOKENS else "unclear"
    except Exception as exc:
        logger.warning("[TEMPORAL-GATE] Haiku call failed (%s); returning unclear.", exc)
        return "unclear"


def _verify_temporal_cap(
    rating: str,
    claim_text: str,
    client: "anthropic.Anthropic",
) -> str:
    """Cap VERIFIED → SPECULATIVE when the claim's primary event is still in the future.

    Only acts on rating=='verified'. DEBUNKED, MISSING, SPECULATIVE are always returned
    unchanged. UNCLEAR or any exception → keep rating (fail-safe, never destructive).
    """
    answer = _call_haiku_temporal_check(client, claim_text, _zurich_date())
    if answer == "future" and rating == "verified":
        logger.warning(
            "[TEMPORAL-GATE] claim classified FUTURE, rating %r → SPECULATIVE. claim=%.120s",
            rating, claim_text.replace("\n", " "),
        )
        return "speculative"
    if answer != "past_or_current":
        logger.warning(
            "[TEMPORAL-GATE] answer=%r, rating=%r → keeping (fail-safe or past/current).",
            answer, rating,
        )
    return rating


# ── Pipeline phases ───────────────────────────────────────────────────────────

_SPECIFICITY_PROMPT = """\
You are a fact-checking specificity gate. Decide whether a claim is specific \
enough to fact-check meaningfully.

CRITICAL RULE — BREAKING NEWS AND UNFAMILIAR EVENTS:
A claim is sufficiently specific if it contains a named actor/institution, a concrete \
action or result, and optionally a date — regardless of whether you recognize the event \
from your training data. Breaking news claims about recent events you do not recognize \
must PASS this gate. Only reject claims that lack a specific actor, specific action, or \
specific verifiable element — never reject because the event seems unfamiliar.

A claim is SPECIFIC (and must pass) if ANY of the following are true:
- It names a real public figure (politician, official, executive, celebrity, etc.)
- It names a real historical or current event (JFK assassination, 9/11, a named war, \
a named policy, a named scandal, etc.)
- It names a specific organisation, institution, law, document, or place — \
even broad institutions count: "the American police", "the US government", \
"the Catholic Church", "the EU", "the FBI"
- It makes a systemic or structural claim about a named institution or named group \
with a specific allegation (e.g. oppression, discrimination, corruption, abuse) — \
ALWAYS PASS these, regardless of whether the claim is phrased as advocacy or normative. \
Example: "The American police is a systematic instrument of oppression of Black people \
and must be abolished" — SPECIFIC, because it names a real institution (American police), \
a real group (Black people), and a specific allegation (systematic oppression). \
The full analysis will evaluate the evidence.
- The alleged actor is vague ("the Deep State", "the CIA", "elites") but the event \
or subject is a named real-world thing — pass it; full analysis will evaluate the evidence
- It contains a named institution/actor, a concrete vote count, date, or numeric result, \
and a topic — even if you have never heard of this event. Example: \
"Das Repräsentantenhaus der USA hat am 3. Juni 2026 mit 215 zu 208 Stimmen \
für den Militärabzug aus dem Iran-Krieg gestimmt." — SPECIFIC. \
"Der Bundestag hat am 3. Juni 2026 mit 500 zu 0 Stimmen beschlossen, Deutschland \
aus der NATO auszutreten." — SPECIFIC. Plausibility is irrelevant here; \
the plausibility check happens later in the analysis pipeline.

A claim is VAGUE (and must be rejected) only if it is entirely content-free:
- No named person, event, organisation, group, or concrete allegation whatsoever
- Pure generalisations with no specific subject: "politicians lie", "the government is bad", \
"something fishy happened", "they are hiding the truth"
- Vague references to a topic without any named actor or concrete result: \
"Die USA haben etwas Wichtiges zum Iran-Krieg beschlossen." — VAGUE, because \
no specific actor, vote count, date, or concrete action is named.

When in doubt, mark SPECIFIC — it is better to analyse a borderline claim \
than to silently reject a historically significant one.

Respond with exactly one line: SPECIFIC or VAGUE\
"""


def _check_specificity(client: anthropic.Anthropic, claim_text: str, lang_name: str = "English") -> tuple[bool, str]:
    """
    Fast pre-flight gate using a cheap model.

    Returns (is_specific, rationale).
    - is_specific=True  → proceed to full analysis; rationale is empty.
    - is_specific=False → claim is too vague; rationale is the localized MISSING message.
    """
    logger.debug("Specificity gate: lang_name=%r", lang_name)
    try:
        resp = client.messages.create(
            model=_SPECIFICITY_MODEL,
            max_tokens=16,
            messages=[{
                "role": "user",
                "content": f"{_SPECIFICITY_PROMPT}\n\nClaim: {claim_text}",
            }],
        )
        text = next(
            (b.text for b in resp.content if hasattr(b, "text") and b.text),
            "",
        ).strip()
    except Exception as exc:
        logger.warning("Specificity check failed (%s); treating claim as specific.", exc)
        return True, ""

    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    verdict = lines[0].upper() if lines else "SPECIFIC"

    if verdict != "VAGUE":
        return True, ""

    rationale = _get_specificity_message(lang_name)
    logger.debug("Specificity gate rejection: lang_name=%r  rationale=%r", lang_name, rationale)
    return False, rationale


_OFF_TOPIC_PROMPT = """\
You are a topic gate for GradedFacts Politics, a political and factual fact-checking tool.

Decide whether the input is a factual claim that can be checked against evidence.

ALWAYS PASS — never reject — any of the following:
- Claims about historical political figures, even if deceased (Hitler, Stalin, Lincoln, etc.)
- Future political predictions: elections, candidates, governments, wars, treaties
- Claims that a historical figure could, will, or would hold a future political role
- Any claim involving a real person in a political or historical context
- Political advocacy claims that contain a specific factual assertion about a real institution,
  policy, or social group — even if phrased as "X should be abolished", "X is oppressive",
  "X systematically discriminates". The factual assertion (does X do Y?) can be checked.
  Examples that MUST PASS:
    "The American police is a systematic instrument of oppression of Black people and must be abolished"
    "The EU migration policy is inhumane and must be reformed"
    "The death penalty disproportionately targets minorities and should be banned"

REJECT only if the input is clearly one of these:
- Personal request or task ("What should I cook?", "Help me write code", "Write me a poem")
- Entertainment or fiction request ("Tell me a joke", "Write a story", "Play a game")
- Pure definition request ("What is inflation?", "What does democracy mean?")
- Pure normative opinion with NO specific factual assertion about any real-world entity
  ("Is capitalism good?", "Which religion is best?", "Is democracy the best system?")
  NOTE: A claim is only a "pure normative opinion" if it contains NO verifiable assertion
  about what a specific institution, person, or group actually does or has done.

When in doubt → PASS. Never reject something that could be a real-world factual or political claim.

Respond with exactly one line: PASS or REJECT\
"""


def _check_off_topic(client: anthropic.Anthropic, claim_text: str, lang_name: str) -> tuple[bool, str]:
    """
    Second pre-flight gate: reject clearly off-topic requests (Haiku only).

    Returns (is_on_topic, rationale).
    - is_on_topic=True  → proceed; rationale is empty.
    - is_on_topic=False → off-topic; rationale is the localized rejection message.
    """
    try:
        resp = client.messages.create(
            model=_SPECIFICITY_MODEL,
            max_tokens=16,
            messages=[{
                "role": "user",
                "content": f"{_OFF_TOPIC_PROMPT}\n\nInput: {claim_text}",
            }],
        )
        text = next(
            (b.text for b in resp.content if hasattr(b, "text") and b.text),
            "",
        ).strip().upper()
    except Exception as exc:
        logger.warning("Off-topic check failed (%s); treating claim as on-topic.", exc)
        return True, ""

    if "REJECT" not in text:
        return True, ""

    return False, _get_off_topic_message(lang_name)


def _phase1_search(claim_text: str) -> str:
    """
    Search for evidence about the claim using Brave Search and/or SearXNG.
    Returns a formatted plain-text findings string, or "" if neither source is configured.
    """
    return search_claim(claim_text)


def _sources_unusable(sources) -> bool:
    """True if the model's sources value cannot yield structured source dicts.

    Unusable means the value will produce zero source objects downstream:
      - missing / None / empty (empty list, "", etc.)
      - a string (the model mis-serialised the array as a JSON-encoded string;
        a non-empty string is truthy so the old `not sources` test missed it)
      - a list/iterable containing zero dict items (e.g. bare URL strings)
    A non-empty list with at least one dict item is usable → returns False.

    Shared by BOTH models (Sonnet _phase2_judgment and Mistral _mistral_phase2_judgment)
    so the re-ask trigger is identical and cannot drift.
    """
    if not sources:
        return True
    if isinstance(sources, str):
        return True
    try:
        return not any(isinstance(s, dict) for s in sources)
    except TypeError:
        # Not iterable (e.g. an int) → cannot yield source dicts.
        return True


# The escape characters the JSON grammar permits after a backslash.
# Anything else (\', \x, \%, …) is an illegal escape and makes the document unparseable.
_JSON_LEGAL_ESCAPES = frozenset('"\\/bfnrtu')


def _repair_json_escapes(raw: str) -> str:
    """Strip backslashes that introduce JSON-illegal escape sequences.

    Single left-to-right pass. Because the scan consumes each backslash together with
    the character it escapes, a legal ``\\\\`` is matched as one unit and the character
    after it is never mistaken for an escaped character. Legal escapes (``\\\\``, ``\\n``,
    ``\\t``, ``\\r``, ``\\"``, ``\\/``, ``\\b``, ``\\f``, ``\\uXXXX``) are emitted unchanged;
    only the backslash of an illegal sequence is dropped, leaving the character it
    wrongly escaped.

    ``u`` is treated as legal without checking the four hex digits: a malformed ``\\u``
    stays malformed and the caller's json.loads retry still fails, which is the
    conservative outcome (fall through to the re-ask, never accept junk).
    """
    def _fix(match: "re.Match[str]") -> str:
        return match.group(0) if match.group(1) in _JSON_LEGAL_ESCAPES else match.group(1)

    return re.sub(r"\\(.)", _fix, raw, flags=re.DOTALL)


def _coerce_sources(sources):
    """If sources is a JSON-encoded string, attempt to parse it into a Python object.

    - str → json.loads succeeds → list   : return the list
    - str → json.loads succeeds → dict   : return [dict]  (single object wrapped)
    - str → json.loads raises: retry once via _repair_json_escapes (illegal escapes only),
      then apply the same list/dict rules to the repaired parse
    - str → still unparseable / parses to non-list/non-dict: return original value unchanged
      (so the downstream _sources_unusable check still catches it and re-ask fires)
    - anything else (list, None, …): return unchanged.

    Shared by BOTH models (Sonnet and Mistral) so coercion behaviour cannot drift.
    Pure function: no logging, no side-effects.
    """
    if not isinstance(sources, str):
        return sources
    try:
        parsed = json.loads(sources)
    except (json.JSONDecodeError, ValueError):
        # Models intermittently emit JSON-illegal escapes (e.g. \' inside "Hussein's").
        # Try one bounded, conservative repair before giving up; if the repair does not
        # yield parseable JSON, return the ORIGINAL value so the existing re-ask fires.
        try:
            parsed = json.loads(_repair_json_escapes(sources))
        except (json.JSONDecodeError, ValueError):
            return sources
    if isinstance(parsed, list):
        return parsed
    if isinstance(parsed, dict):
        return [parsed]
    return sources


def _log_source_parse_failure(sources, model_label: str) -> None:
    """Log why a string `sources` value could not be parsed, after the repair retry.

    Diagnostics only — never changes control flow, never raises.  Kept OUT of
    _coerce_sources so that helper stays pure (see its docstring); called from the
    Phase 2 call sites of BOTH models so the two legs cannot drift.

    The decisive field is repair_changed:
      False → _repair_json_escapes had nothing to strip, so the document is not
              broken by an illegal escape at all (e.g. an unescaped `"` inside a
              string value, a raw control character, a malformed \\uXXXX).
      True  → an illegal escape WAS stripped and the document is still broken,
              i.e. it carries a second, independent defect.
    """
    if not isinstance(sources, str):
        return
    repaired = _repair_json_escapes(sources)
    try:
        json.loads(repaired)
    except (json.JSONDecodeError, ValueError) as exc:
        pos = getattr(exc, "pos", 0)
        logger.warning(
            "[SOURCE-PARSE-FAIL] (%s): msg=%s pos=%s lineno=%s colno=%s "
            "repair_changed=%s window=%r",
            model_label,
            getattr(exc, "msg", str(exc)), pos,
            getattr(exc, "lineno", None), getattr(exc, "colno", None),
            repaired != sources,
            repaired[max(0, pos - 60):pos + 60],
        )


def _phase2_judgment(client: anthropic.Anthropic, claim_text: str, search_findings: str, lang_instruction: str = "") -> dict:
    """
    Force Claude to emit a submit_judgment tool call with structured source evaluations.
    Raises RuntimeError if the model does not return the expected tool call.
    """
    logger.warning(
        "[PHASE2-INPUT] findings_len=%d findings_empty=%s",
        len(search_findings), not bool(search_findings),
    )
    user_content = f"Claim to evaluate:\n{claim_text}"
    if search_findings:
        user_content += f"\n\nResearch findings from web search:\n{search_findings}"
        user_content += _PROXIMAL_EVIDENCE_BLOCK
    if lang_instruction:
        user_content += f"\n\n{lang_instruction}"

    # temperature=0 makes the rating deterministic: the same claim and the same
    # evidence must always produce the same rating, source tiers, and rationale.
    # Phase 1 intentionally omits this so query variation can surface different sources.
    resp = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        temperature=0,
        system=_cached_system(),
        tools=[_JUDGMENT_TOOL],
        tool_choice={"type": "tool", "name": "submit_judgment"},
        messages=[{"role": "user", "content": user_content}],
    )

    tool_block = next(
        (b for b in resp.content if b.type == "tool_use" and b.name == "submit_judgment"),
        None,
    )
    if tool_block is None:
        raise RuntimeError("Model did not return a submit_judgment tool call.")

    raw = tool_block.input
    logger.warning(
        "[SONNET-RAW] claim rating=%r stop_reason=%r rationale_excerpt=%.120s",
        raw.get("rating"),
        getattr(resp, "stop_reason", None),
        raw.get("rationale", "").replace("\n", " "),
    )
    # Coerce first: if the model returned sources as a valid JSON string, parse it
    # into a real list before the unusable check — so a parseable string does NOT
    # trigger a re-ask and is returned directly.  Genuinely broken strings are
    # returned unchanged by _coerce_sources and still fail _sources_unusable.
    _raw_sources = _coerce_sources(raw.get("sources"))
    _log_source_parse_failure(_raw_sources, "Claude")
    raw = {**raw, "sources": _raw_sources}
    # Re-ask only if sources are still unusable after coercion.
    if _sources_unusable(_raw_sources) and search_findings:
        logger.warning(
            "[SOURCE-REASK] (Claude): unusable sources (type=%s) → re-asking",
            type(_raw_sources).__name__,
        )
        if isinstance(_raw_sources, str):
            _src_len = len(_raw_sources)
            _src_head = repr(_raw_sources[:500])
            _src_tail = repr(_raw_sources[-200:]) if _src_len > 500 else ""
            logger.warning(
                "[SOURCE-REASK-CONTENT] (Claude): string sources len=%d head=%s%s",
                _src_len, _src_head,
                f" tail={_src_tail}" if _src_tail else "",
            )
        else:
            logger.warning(
                "[SOURCE-REASK-CONTENT] (Claude): non-str unusable sources repr=%.200s",
                repr(_raw_sources),
            )
        reask_sources = _claude_reask_sources(client, claim_text, search_findings, raw)
        if reask_sources:
            logger.warning("[SOURCE-REASK-RESULT] (Claude): got %d sources", len(reask_sources))
        else:
            logger.warning(
                "[SOURCE-REASK-RESULT] (Claude): got 0 sources — reask returned type=%s repr=%.200s",
                type(reask_sources).__name__, repr(reask_sources),
            )
        if reask_sources:
            raw = {**raw, "sources": reask_sources}
    final_rating = _verify_rating_consistency(
        raw.get("rationale", ""), raw.get("rating", "").lower(), client,
        claim_text=claim_text,
    )
    final_rating = _verify_temporal_cap(final_rating, claim_text, client)
    return {**raw, "rating": final_rating}


def _claude_reask_sources(
    client: "anthropic.Anthropic",
    claim_text: str,
    search_findings: str,
    original_data: dict,
) -> list:
    """
    Single targeted re-ask for the sources array when Sonnet returned sources:[]
    despite non-empty findings.  Keeps original rating + rationale; returns only
    the new sources list ([] on failure or still-empty response).
    """
    reask_content = (
        f"Claim to evaluate:\n{claim_text}\n\n"
        f"Research findings from web search:\n{search_findings}\n\n"
        f"Your previous rating: {original_data.get('rating', '')}\n"
        f"Your previous rationale: {original_data.get('rationale', '')}\n\n"
        f"{_SOURCE_REASK_PROMPT}"
    )
    try:
        resp = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=2048,
            temperature=0,
            system=_cached_system(),
            tools=[_SOURCES_ONLY_TOOL],
            tool_choice={"type": "tool", "name": "submit_sources"},
            messages=[{"role": "user", "content": reask_content}],
        )
        tool_block = next(
            (b for b in resp.content if b.type == "tool_use" and b.name == "submit_sources"),
            None,
        )
        if tool_block is None:
            logger.warning(
                "[SOURCE-REASK-EMPTY] (Claude): no submit_sources tool block in response"
            )
            return []
        # Coerce the re-ask's OWN return value exactly as the first call's is coerced
        # (engine.py Phase 2): a valid JSON-string array from submit_sources used to be
        # discarded untouched here — the one asymmetry between the first call and the retry.
        _reask_raw = tool_block.input.get("sources")
        sources = _coerce_sources(_reask_raw)
        if not sources:
            logger.warning(
                "[SOURCE-REASK-EMPTY] (Claude): sources absent/None/empty — type=%s repr=%.200s",
                type(_reask_raw).__name__, repr(_reask_raw),
            )
            return []
        if not isinstance(sources, list):
            _log_source_parse_failure(sources, "Claude re-ask")
            logger.warning(
                "[SOURCE-REASK-EMPTY] (Claude): sources not a list after coercion — "
                "type=%s repr=%.200s",
                type(sources).__name__, repr(sources),
            )
            return []
        return sources
    except Exception as exc:
        logger.warning("[SOURCE-REASK] Claude re-ask call failed (%s)", exc)
        return []


# ── Public entry point ────────────────────────────────────────────────────────

def _deactivate_prior_judgments(session, claim_id: str) -> None:
    """Set is_active=False on all currently active judgments for claim_id.

    Runs inside the caller's open transaction.  no_autoflush prevents premature
    flushing of pending ORM objects (e.g. EvaluatedSources that already carry the
    new judgment_id but whose Judgment row hasn't been inserted yet), which would
    violate the FK constraint on PostgreSQL.
    """
    with session.no_autoflush:
        session.execute(
            update(Judgment)
            .where(Judgment.claim_id == claim_id, Judgment.is_active.is_(True))
            .values(is_active=False)
            .execution_options(synchronize_session=False)
        )


def analyze_claim(claim_id: str, session, analyst: str = "claude-sonnet-4-6", user_language: str | None = None) -> Judgment:
    """
    Run the full epistemic analysis pipeline for a claim.

    All DB writes are deferred until the pipeline completes successfully.
    If anything raises before session.commit(), nothing is stored and the
    claim remains with active_judgment=null.
    """
    from sqlalchemy.orm import Session  # local import avoids top-level cycle risk

    claim = session.get(Claim, claim_id)
    if claim is None:
        raise ValueError(f"Claim {claim_id} not found")

    client = _get_client()

    # Resolve claim language early so both pre-flight gates can use it.
    if user_language:
        lang_name = _resolve_ui_language(user_language)
        logger.debug("UI language resolved: %r → %r", user_language, lang_name)
    else:
        lang_name = _detect_language(claim.text)
    lang_instruction = _build_lang_instruction(lang_name)
    if lang_instruction:
        logger.debug("Claim language: %s.", lang_name)

    # Pre-flight gate 1: reject claims that are too vague to fact-check meaningfully.
    logger.debug(
        "specificity gate: user_language=%r  resolved=%r  lang_name=%r",
        user_language,
        _resolve_ui_language(user_language) if user_language else None,
        lang_name,
    )
    is_specific, vague_rationale = _check_specificity(client, claim.text, lang_name)
    if not is_specific:
        judgment = Judgment(
            claim_id=claim_id,
            rating=EpistemicRating.MISSING,
            rationale=vague_rationale,
            analyst=analyst,
            is_active=True,
            model_claude=analyst,
            registry_version=_get_registry_version(),
            prompt_version=RULE_VERSION,
        )
        _deactivate_prior_judgments(session, claim_id)
        session.add(judgment)
        session.commit()
        session.refresh(judgment)
        return judgment

    # Pre-flight gate 2: reject clearly off-topic requests.
    is_on_topic, off_topic_rationale = _check_off_topic(client, claim.text, lang_name)
    if not is_on_topic:
        judgment = Judgment(
            claim_id=claim_id,
            rating=EpistemicRating.MISSING,
            rationale=off_topic_rationale,
            analyst=analyst,
            is_active=True,
            model_claude=analyst,
            registry_version=_get_registry_version(),
            prompt_version=RULE_VERSION,
        )
        _deactivate_prior_judgments(session, claim_id)
        session.add(judgment)
        session.commit()
        session.refresh(judgment)
        return judgment

    # Phase 1: gather evidence via web search (best-effort)
    search_findings = _phase1_search(claim.text)
    logger.warning(
        "[PHASE1-OUTPUT] claim=%s findings_len=%d findings_empty=%s",
        claim_id, len(search_findings), not bool(search_findings),
    )

    # Empty-search gate: if no sources were found, issue MISSING immediately.
    # GradedFacts never judges from model memory — only from retrieved web evidence.
    if not search_findings:
        judgment = Judgment(
            claim_id=claim_id,
            rating=EpistemicRating.MISSING,
            rationale=_get_no_search_results_message(lang_name),
            analyst=analyst,
            is_active=True,
            model_claude=analyst,
            registry_version=_get_registry_version(),
            prompt_version=RULE_VERSION,
        )
        _deactivate_prior_judgments(session, claim_id)
        session.add(judgment)
        session.commit()
        session.refresh(judgment)
        return judgment

    # Phase 2: structured judgment (forced tool call)
    data = _phase2_judgment(client, claim.text, search_findings, lang_instruction)

    # Apply independence registry + quality checks before rating derivation.
    # This overrides Claude's own is_independent assessment for known compromised
    # institutions and caps their relevance_score at COMPROMISED_SCORE_CAP.
    raw_sources = data.get("sources") or []
    if isinstance(raw_sources, str):
        # Guard: model occasionally returns sources as a JSON-encoded string.
        try:
            raw_sources = json.loads(raw_sources)
        except (json.JSONDecodeError, ValueError):
            logger.warning("claim %s: could not parse sources JSON string; ignoring sources.", claim_id)
            raw_sources = []
    sources_data: list[dict] = [
        ev
        for ev in (evaluate_source(src) for src in raw_sources[:MAX_SOURCES] if isinstance(src, dict))
        if ev is not None
    ]

    # Pre-generate the judgment ID so source rows can reference it before the
    # Judgment object is created (sources are staged first; both are committed together).
    _pending_judgment_id = str(uuid.uuid4())

    # Persist EvaluatedSource objects IMMEDIATELY after sources_data is available —
    # before the rating derivation loop, before any Hard Rule, before any other logic
    # that could raise and prevent session.commit() from being reached.
    no_url = sum(1 for s in sources_data if not s.get("url"))
    if no_url:
        logger.warning(
            "claim %s: %d source(s) have no URL and will use title as fallback", claim_id, no_url
        )
    evaluated_sources = [
        EvaluatedSource(
            claim_id=claim_id,
            judgment_id=_pending_judgment_id,
            url=src.get("url") or src.get("title") or "",
            tier=SourceTier(src.get("tier", "tertiary")),
            is_independent=independence_bool(src.get("is_independent", True)),
            independence_label=independence_label(src.get("is_independent", True)),
            affiliation_note=src.get("affiliation_note"),
            relevance_score=max(0.0, min(1.0, float(src.get("relevance_score") or 0.5))),
            excerpt=src.get("excerpt"),
            supports_claim=bool(src.get("supports_claim", False)),
        )
        for src in sources_data
        if src.get("url") or src.get("title")
    ]
    logger.warning("[DEBUG sources] claim_id=%s evaluated_sources=%d", claim_id, len(evaluated_sources))
    logger.warning(
        "claim %s: staging %d EvaluatedSource object(s) with session.add_all() "
        "[engine.py — before rating derivation and Hard Rule]",
        claim_id, len(evaluated_sources),
    )
    logger.warning("[DEBUG sources] claim_id=%s saving=%d", claim_id, len(evaluated_sources))
    session.add_all(evaluated_sources)

    # THE counting rule — one shared function for both pipelines (count_sources above).
    _c = count_sources(sources_data, claim_id=claim_id, leg=" (engine)")
    annotate_source_rows(list(zip(evaluated_sources, [s for s in sources_data if s.get("url") or s.get("title")])),
                         {"claude": _c.status})
    verifying_tiers, debunking_tiers = _c.verifying_tiers, _c.debunking_tiers
    has_independent_qualifying = _c.has_independent_qualifying
    independent_secondary_verifying_count = _c.independent_secondary_verifying
    verifying_count, debunking_count = _c.verifying, _c.debunking
    logger.warning(
        "claim %s [hard rule pre-check] has_independent_qualifying=%s "
        "verifying=%s debunking=%s verifying_tiers=%s debunking_tiers=%s",
        claim_id, has_independent_qualifying, verifying_count, debunking_count,
        [t.value for t in verifying_tiers],
        [t.value for t in debunking_tiers],
    )

    derived_rating = derive_rating(EvidenceSummary(
        verifying_tiers=verifying_tiers,
        debunking_tiers=debunking_tiers,
        has_independent_qualifying_source=has_independent_qualifying,
        verifying=verifying_count,
        debunking=debunking_count,
    ))

    # Model's explicit rating always takes precedence; derive_rating() is fallback only.
    model_rating_str = data.get("rating")
    if model_rating_str:
        try:
            rating = EpistemicRating(model_rating_str)
        except ValueError:
            logger.warning(
                "Model returned unknown rating %r for claim %s; using derived rating %s.",
                model_rating_str, claim_id, derived_rating,
            )
            rating = derived_rating
    else:
        rating = derived_rating

    # Threshold caps: enforce THE RULE on model-declared VERIFIED and DEBUNKED (symmetric).
    # Only caps downward — never upgrades a lower rating.
    rating, _cap = apply_threshold_caps(rating, verifying_count, debunking_count)
    if _cap:
        logger.warning(
            "[THRESHOLD-CAP] claim %s: %s (verifying independent=%d soft_state=%d neutral=%d "
            "counted=%d; debunking independent=%d soft_state=%d neutral=%d counted=%d; need %d).",
            claim_id, _cap,
            verifying_count.independent, verifying_count.soft_state, verifying_count.neutral,
            counted_sources(verifying_count),
            debunking_count.independent, debunking_count.soft_state, debunking_count.neutral,
            counted_sources(debunking_count),
            MIN_VERIFIED_SOURCES,
        )

    # Hard quality gate — cannot be overridden by model judgment.
    # VERIFIED and DEBUNKED require at least one independent primary or secondary source.
    if not has_independent_qualifying and rating in (EpistemicRating.VERIFIED, EpistemicRating.DEBUNKED):
        logger.warning(
            "claim %s: hard quality gate FIRED — model said %s but "
            "has_independent_qualifying=False → overriding to SPECULATIVE. "
            "Sources seen: %s",
            claim_id, rating,
            [s.get("url", "") for s in sources_data],
        )
        rating = EpistemicRating.SPECULATIVE

    # Hard Rule: 0 sources → MISSING.
    # SPECULATIVE requires at least some evidence; zero sources = no basis for any judgment.
    if not sources_data and rating == EpistemicRating.SPECULATIVE:
        logger.warning(
            "claim %s: hard quality gate FIRED — 0 sources found; "
            "SPECULATIVE overridden to MISSING (no evidence basis).",
            claim_id,
        )
        rating = EpistemicRating.MISSING

    raw_leaning = data.get("political_leaning", "none")
    political_leaning = raw_leaning if raw_leaning in ("left", "right", "none") else "none"

    judgment = Judgment(
        id=_pending_judgment_id,
        claim_id=claim_id,
        rating=rating,
        rationale=data["rationale"],
        analyst=analyst,
        is_active=True,
        political_leaning=political_leaning,
        model_claude=analyst,
        registry_version=_get_registry_version(),
        prompt_version=RULE_VERSION,
        claude_rating=rating.value,
        mistral_rating=None,
    )

    _deactivate_prior_judgments(session, claim_id)
    session.add(judgment)
    session.commit()
    session.refresh(judgment)

    return judgment
