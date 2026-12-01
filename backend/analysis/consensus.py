"""
ConsensusEngine — runs Claude (primary) and Mistral (secondary) in parallel for
cross-validation. The two pipelines are fully independent: each model uses its own
search infrastructure and neither shares findings with the other.

Pipeline:
  1. Specificity gate        — Claude Haiku (fast pre-flight, same as engine.py)
  2. Phase 1 (Claude)        — Claude Sonnet web search → findings for Claude Phase 2
  3. Phase 2 parallel:
       Claude  — uses Claude's own Phase 1 findings
       Mistral — calls Brave Search independently; receives "" if BRAVE_API_KEY is
                 absent or the Brave request fails (no cross-contamination with
                 Claude's findings)
  4. Consensus resolution    — agree → that rating; disagree → SPECULATIVE

Mistral is optional: if MISTRAL_API_KEY is absent or Mistral's Phase 2 fails,
the function falls back gracefully to the Claude-only result (models_agree=None).
"""

from __future__ import annotations

import json
import logging
import uuid
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
from dataclasses import dataclass
from typing import NamedTuple

from mistralai.client import Mistral

from backend.analysis.engine import (
    MAX_SOURCES,
    MIN_RELEVANCE_SCORE,
    _JUDGMENT_TOOL,
    _PROXIMAL_EVIDENCE_BLOCK,
    _SOURCE_REASK_PROMPT,
    _SOURCES_ONLY_TOOL,
    _SYSTEM_PROMPT,
    _build_lang_instruction,
    _check_off_topic,
    _check_specificity,
    _deactivate_prior_judgments,
    _detect_language,
    _get_client,
    _get_registry_version,
    _phase1_search,
    _phase2_judgment,
    _sources_unusable,
    _strong_source_domains, is_soft_state_source,
    _coerce_sources,
    _get_no_search_results_message,
    _log_source_parse_failure,
    _verify_rating_consistency,
    _verify_temporal_cap,
    _zurich_date,
)
from sqlalchemy import func, select as _sa_select, update

from backend.analysis.rating import (
    EpistemicRating, EvidenceSummary, MIN_VERIFIED_SOURCES, SourceTier, ThresholdCount,
    RULE_VERSION, apply_threshold_caps, counted_sources, derive_rating, threshold_met,
)
from backend.analysis.engine import independence_bool, independence_label
from backend.config import settings
from backend.db.models import Claim, EvaluatedSource, Judgment
from backend.sources.agencies import detect_wire_agency
from backend.sources.evaluator import evaluate_source, institution_slot
from backend.sources.search import search_claim

logger = logging.getLogger(__name__)

_MISTRAL_MODEL = "mistral-large-2512"
_CLAUDE_MODEL = "claude-sonnet-4-6"

# ── Mistral tool definition (Mistral uses OpenAI-compatible function format) ──

_MISTRAL_JUDGMENT_TOOL = {
    "type": "function",
    "function": {
        "name": "submit_judgment",
        "description": _JUDGMENT_TOOL["description"],
        "parameters": _JUDGMENT_TOOL["input_schema"],
    },
}

_MISTRAL_SOURCES_ONLY_TOOL = {
    "type": "function",
    "function": {
        "name": "submit_sources",
        "description": _SOURCES_ONLY_TOOL["description"],
        "parameters": _SOURCES_ONLY_TOOL["input_schema"],
    },
}

# ── Mistral client (lazy singleton) ──────────────────────────────────────────

_mistral_client: Mistral | None = None


def _get_mistral_client() -> Mistral:
    global _mistral_client
    if not settings.mistral_api_key:
        raise RuntimeError("MISTRAL_API_KEY is not configured")
    if _mistral_client is None:
        _mistral_client = Mistral(api_key=settings.mistral_api_key, timeout_ms=90000)
    return _mistral_client


# ── Mistral Phase 2 ───────────────────────────────────────────────────────────

def _mistral_phase2_judgment(claim_text: str, search_findings: str, lang_instruction: str = "") -> dict:
    """
    Force Mistral to emit a submit_judgment tool call.
    Returns the parsed tool input dict (same schema as Claude's Phase 2).
    Raises RuntimeError if the model does not return the expected tool call.
    """
    client = _get_mistral_client()
    logger.warning(
        "[PHASE2-INPUT] (mistral) findings_len=%d findings_empty=%s",
        len(search_findings), not bool(search_findings),
    )

    user_content = f"Claim to evaluate:\n{claim_text}"
    if search_findings:
        user_content += f"\n\nResearch findings from web search:\n{search_findings}"
        user_content += _PROXIMAL_EVIDENCE_BLOCK
    if lang_instruction:
        user_content += f"\n\n{lang_instruction}"

    response = client.chat.complete(
        model=_MISTRAL_MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT.format(current_date=_zurich_date())},
            {"role": "user", "content": user_content},
        ],
        tools=[_MISTRAL_JUDGMENT_TOOL],
        tool_choice="any",
    )

    choice = response.choices[0]
    tool_calls = choice.message.tool_calls
    if not tool_calls:
        raise RuntimeError("Mistral did not return any tool calls.")

    call = tool_calls[0]
    if call.function.name != "submit_judgment":
        raise RuntimeError(
            f"Mistral returned unexpected tool '{call.function.name}'; expected 'submit_judgment'."
        )

    args = call.function.arguments
    if isinstance(args, str):
        args = json.loads(args)
    logger.warning(
        "Mistral raw response — rating: %r | finish_reason=%r | rationale: %.500s",
        args.get("rating"),
        getattr(choice, "finish_reason", None),
        args.get("rationale", ""),
    )
    # Coerce first: if the model returned sources as a valid JSON string, parse it
    # into a real list before the unusable check — so a parseable string does NOT
    # trigger a re-ask and is returned directly.  Genuinely broken strings are
    # returned unchanged by _coerce_sources and still fail _sources_unusable.
    _raw_sources = _coerce_sources(args.get("sources"))
    _log_source_parse_failure(_raw_sources, "Mistral")
    args = {**args, "sources": _raw_sources}
    # Re-ask only if sources are still unusable after coercion.
    if _sources_unusable(_raw_sources) and search_findings:
        logger.warning(
            "[SOURCE-REASK] (Mistral): unusable sources (type=%s) → re-asking",
            type(_raw_sources).__name__,
        )
        if isinstance(_raw_sources, str):
            _src_len = len(_raw_sources)
            _src_head = repr(_raw_sources[:500])
            _src_tail = repr(_raw_sources[-200:]) if _src_len > 500 else ""
            logger.warning(
                "[SOURCE-REASK-CONTENT] (Mistral): string sources len=%d head=%s%s",
                _src_len, _src_head,
                f" tail={_src_tail}" if _src_tail else "",
            )
        else:
            logger.warning(
                "[SOURCE-REASK-CONTENT] (Mistral): non-str unusable sources repr=%.200s",
                repr(_raw_sources),
            )
        reask_sources = _mistral_reask_sources(claim_text, search_findings, args)
        if reask_sources:
            logger.warning("[SOURCE-REASK-RESULT] (Mistral): got %d sources", len(reask_sources))
        else:
            logger.warning(
                "[SOURCE-REASK-RESULT] (Mistral): got 0 sources — reask returned type=%s repr=%.200s",
                type(reask_sources).__name__, repr(reask_sources),
            )
        if reask_sources:
            args = {**args, "sources": reask_sources}
    # Pass the real claim text and an explicit Anthropic client — identical to the
    # Sonnet call site in engine.py:876 so Haiku evaluates both models' ratings
    # against the same claim context.
    final_rating = _verify_rating_consistency(
        args.get("rationale", ""), args.get("rating", "").lower(), _get_client(),
        claim_text=claim_text,
    )
    final_rating = _verify_temporal_cap(final_rating, claim_text, _get_client())
    return {**args, "rating": final_rating}


def _mistral_reask_sources(
    claim_text: str,
    search_findings: str,
    original_data: dict,
) -> list:
    """
    Single targeted re-ask for the sources array when Mistral returned sources:[]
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
        client = _get_mistral_client()
        response = client.chat.complete(
            model=_MISTRAL_MODEL,
            temperature=0,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT.format(current_date=_zurich_date())},
                {"role": "user", "content": reask_content},
            ],
            tools=[_MISTRAL_SOURCES_ONLY_TOOL],
            tool_choice="any",
        )
        tool_calls = response.choices[0].message.tool_calls
        if not tool_calls:
            logger.warning(
                "[SOURCE-REASK-EMPTY] (Mistral): no submit_sources tool call in response"
            )
            return []
        reask_args = tool_calls[0].function.arguments
        if isinstance(reask_args, str):
            reask_args = json.loads(reask_args)
        # Coerce the re-ask's OWN return value exactly as the first call's is coerced —
        # identical to the Claude re-ask (engine.py) so the two legs cannot drift.
        _reask_raw = reask_args.get("sources")
        sources = _coerce_sources(_reask_raw)
        if not sources:
            logger.warning(
                "[SOURCE-REASK-EMPTY] (Mistral): sources absent/None/empty — type=%s repr=%.200s",
                type(_reask_raw).__name__, repr(_reask_raw),
            )
            return []
        if not isinstance(sources, list):
            _log_source_parse_failure(sources, "Mistral re-ask")
            logger.warning(
                "[SOURCE-REASK-EMPTY] (Mistral): sources not a list after coercion — "
                "type=%s repr=%.200s",
                type(sources).__name__, repr(sources),
            )
            return []
        return sources
    except Exception as exc:
        logger.warning("[SOURCE-REASK] Mistral re-ask call failed (%s)", exc)
        return []


def _mistral_search_and_judge(claim_text: str, lang_instruction: str = "") -> dict:
    """
    Mistral's independent Phase 1+2: fetch search findings then run Phase 2 judgment.
    Runs inside the Phase 2 ThreadPoolExecutor alongside Claude's thread.
    If search returns no results, raises RuntimeError so the executor exception
    handler drops the Mistral leg and Claude decides alone.
    """
    logger.info("_mistral_search_and_judge called")
    search_findings = search_claim(claim_text)
    logger.warning(
        "[PHASE1-OUTPUT] (mistral) findings_len=%d findings_empty=%s",
        len(search_findings), not bool(search_findings),
    )
    if not search_findings:
        raise RuntimeError("Mistral search returned no results")
    return _mistral_phase2_judgment(claim_text, search_findings, lang_instruction)


def _claude_search_and_judge(claim_text: str, lang_instruction: str = "") -> dict:
    """
    Claude's independent Phase 1+2: fetch search findings then run Phase 2 judgment.
    Mirrors _mistral_search_and_judge — runs inside the ThreadPoolExecutor and raises
    RuntimeError on empty search so the exception handler drops this leg and lets
    Mistral decide alone.
    """
    logger.info("_claude_search_and_judge called")
    search_findings = _phase1_search(claim_text)
    logger.warning(
        "[PHASE1-OUTPUT] (claude consensus) findings_len=%d findings_empty=%s",
        len(search_findings), not bool(search_findings),
    )
    if not search_findings:
        raise RuntimeError("Claude search returned no results")
    return _phase2_judgment(_get_client(), claim_text, search_findings, lang_instruction)


# ── Consensus resolution ──────────────────────────────────────────────────────

def _source_quality_score(sources: list[dict]) -> tuple[int, int]:
    """Return (primary_independent_count, secondary_independent_count) at or above MIN_RELEVANCE_SCORE.

    Agency cascade dedup applies to the secondary count: multiple independent secondary
    sources attributed to the same wire agency count as one (symmetric with engine.py).
    """
    primary = 0
    secondary = 0
    seen_agencies: set[str] = set()
    for src in sources:
        if float(src.get("relevance_score", 0.0)) < MIN_RELEVANCE_SCORE:
            continue
        if not independence_bool(src.get("is_independent", True)):
            continue
        if src.get("is_independent") == "neutral":
            continue   # neutral sources never decide a model comparison (2026-12-01)
        tier = src.get("tier", "tertiary")
        if tier == "primary":
            primary += 1
        elif tier == "secondary":
            _agency = detect_wire_agency(src.get("title", ""), src.get("excerpt", ""))
            if _agency:
                if _agency in seen_agencies:
                    continue
                seen_agencies.add(_agency)
            secondary += 1
    return primary, secondary


def _polarity_margin_met(winner: tuple[int, int], loser: tuple[int, int]) -> bool:
    """True when the stronger side has a clear quality margin for a verified↔debunked tiebreak.

    Margin is met when the winner has ≥1 more independent primary source, OR
    equal primaries AND ≥2 more independent secondaries.
    """
    w_p, w_s = winner
    l_p, l_s = loser
    return w_p > l_p or (w_p == l_p and w_s - l_s >= 2)


def _own_side_quality(
    rating: EpistemicRating | None,
    verifying_quality: tuple[int, int],
    debunking_quality: tuple[int, int],
) -> tuple[int, int] | None:
    """Quality of the sources pointing in the leg's OWN direction: supporting sources for a
    VERIFIED leg, contradicting sources for a DEBUNKED leg. None for any other rating."""
    if rating is EpistemicRating.VERIFIED:
        return verifying_quality
    if rating is EpistemicRating.DEBUNKED:
        return debunking_quality
    return None


def _resolve_consensus(
    claude_rating: EpistemicRating | None,
    mistral_rating: EpistemicRating | None,
    *,
    claude_source_quality: tuple[int, int] = (0, 0),
    mistral_source_quality: tuple[int, int] = (0, 0),
    claude_verifying_met: bool = False,
    mistral_verifying_met: bool = False,
    claude_polarity_quality: tuple[int, int] | None = None,
    mistral_polarity_quality: tuple[int, int] | None = None,
) -> tuple[EpistemicRating, bool | None]:
    """
    Returns (consensus_rating, models_agree).

    Resolution order (first match wins):
      0. claude_rating is None                     → pass through Mistral's rating; models_agree=None.
      1. mistral_rating is None                    → pass through Claude's rating; models_agree=None.
      2. Both identical                             → that shared rating; models_agree=True.
      3. DEBUNKED + MISSING (either order)          → DEBUNKED (stronger signal wins); models_agree=False.
      3b. DEBUNKED + SPECULATIVE (Marc decision 2026-11-30): a surviving DEBUNKED already met the
          ≥3-independent counter-evidence threshold (apply_threshold_caps). If the SPECULATIVE leg's
          own sources meet the VERIFIED threshold too → MISSING (strong evidence both ways);
          otherwise → DEBUNKED. Never SPECULATIVE: a contradicted claim must not look plausible.
      4. VERIFIED + DEBUNKED (polarity conflict)    → quality tiebreaker with clear-margin requirement.
         Each leg is weighed by the independent sources pointing in ITS OWN direction
         (claude_/mistral_polarity_quality: supporting for VERIFIED, contradicting for DEBUNKED,
         institution-slot + agency dedup); falls back to *_source_quality when not given:
           - stronger side wins only if it has ≥1 more independent primary, OR equal primaries
             AND ≥2 more independent secondaries; logs [CONSENSUS-POLARITY]; models_agree=False.
           - otherwise → MISSING (strong evidence both ways, consistent with 3b; Marc decision
             2026-12-01); logs [CONSENSUS-POLARITY]; models_agree=False.
      5. Lexicographic source quality tiebreaker for all other conflicts: compare
         (primary_indep, secondary_indep); strictly higher tuple wins;
         logs [CONSENSUS-TIEBREAK]; models_agree=False.
      6. All other conflicts                        → SPECULATIVE (conservative floor); models_agree=False.
    """
    if claude_rating is None:
        return mistral_rating, None  # type: ignore[return-value]
    if mistral_rating is None:
        return claude_rating, None
    if claude_rating == mistral_rating:
        return claude_rating, True

    pair = {claude_rating, mistral_rating}
    if pair == {EpistemicRating.DEBUNKED, EpistemicRating.MISSING}:
        return EpistemicRating.DEBUNKED, False

    if pair == {EpistemicRating.DEBUNKED, EpistemicRating.SPECULATIVE}:
        spec_met = claude_verifying_met if claude_rating is EpistemicRating.SPECULATIVE else mistral_verifying_met
        logger.warning(
            "[CONSENSUS-DEBUNKED-SPECULATIVE] claude=%s mistral=%s speculative_leg_verifying_met=%s → %s",
            claude_rating.value, mistral_rating.value, spec_met, "missing" if spec_met else "debunked",
        )
        return (EpistemicRating.MISSING if spec_met else EpistemicRating.DEBUNKED), False

    # Polarity conflict (verified ↔ debunked): requires a clear quality margin.
    if pair == {EpistemicRating.VERIFIED, EpistemicRating.DEBUNKED}:
        # Weigh each leg only by the sources that point in its own direction (review 3,
        # 2026-12-01): counting contradicting or duplicate sources let VERIFIED win
        # against ≥3 independent counter-sources.
        if claude_polarity_quality is not None:
            claude_source_quality = claude_polarity_quality
        if mistral_polarity_quality is not None:
            mistral_source_quality = mistral_polarity_quality
        if claude_source_quality > mistral_source_quality and _polarity_margin_met(
            claude_source_quality, mistral_source_quality
        ):
            logger.warning(
                "[CONSENSUS-POLARITY] claude=%s mistral=%s → %s (margin-met: "
                "claude P/I=%d S/I=%d vs mistral P/I=%d S/I=%d)",
                claude_rating.value, mistral_rating.value, claude_rating.value,
                claude_source_quality[0], claude_source_quality[1],
                mistral_source_quality[0], mistral_source_quality[1],
            )
            return claude_rating, False
        if mistral_source_quality > claude_source_quality and _polarity_margin_met(
            mistral_source_quality, claude_source_quality
        ):
            logger.warning(
                "[CONSENSUS-POLARITY] claude=%s mistral=%s → %s (margin-met: "
                "claude P/I=%d S/I=%d vs mistral P/I=%d S/I=%d)",
                claude_rating.value, mistral_rating.value, mistral_rating.value,
                claude_source_quality[0], claude_source_quality[1],
                mistral_source_quality[0], mistral_source_quality[1],
            )
            return mistral_rating, False
        logger.warning(
            "[CONSENSUS-POLARITY] claude=%s mistral=%s → missing (margin-not-met: "
            "claude P/I=%d S/I=%d vs mistral P/I=%d S/I=%d)",
            claude_rating.value, mistral_rating.value,
            claude_source_quality[0], claude_source_quality[1],
            mistral_source_quality[0], mistral_source_quality[1],
        )
        return EpistemicRating.MISSING, False

    # Lexicographic source quality tiebreaker for all other conflicts.
    if claude_source_quality > mistral_source_quality:
        logger.warning(
            "[CONSENSUS-TIEBREAK] claude=%s mistral=%s → %s "
            "(claude P/I=%d S/I=%d vs mistral P/I=%d S/I=%d)",
            claude_rating.value, mistral_rating.value, claude_rating.value,
            claude_source_quality[0], claude_source_quality[1],
            mistral_source_quality[0], mistral_source_quality[1],
        )
        return claude_rating, False
    if mistral_source_quality > claude_source_quality:
        logger.warning(
            "[CONSENSUS-TIEBREAK] claude=%s mistral=%s → %s "
            "(claude P/I=%d S/I=%d vs mistral P/I=%d S/I=%d)",
            claude_rating.value, mistral_rating.value, mistral_rating.value,
            claude_source_quality[0], claude_source_quality[1],
            mistral_source_quality[0], mistral_source_quality[1],
        )
        return mistral_rating, False

    return EpistemicRating.SPECULATIVE, False


# ── Source processing (shared logic, same rules as engine.py) ─────────────────

class ProcessedSources(NamedTuple):
    sources_data: list[dict]
    derived: EpistemicRating
    has_independent_qualifying: bool
    independent_secondary_verifying: int
    verifying_tiers: list[SourceTier]
    verifying: ThresholdCount
    debunking: ThresholdCount
    # (independent primary, independent secondary) per side, same dedup as the threshold
    # count — input of the polarity tiebreak (each leg weighed by its own direction).
    verifying_quality: tuple[int, int] = (0, 0)
    debunking_quality: tuple[int, int] = (0, 0)


def _process_sources(
    sources_raw: list[dict],
) -> ProcessedSources:
    """
    Apply evaluate_source(), filter by relevance, downgrade non-independent primaries,
    and derive an algorithmic rating from the resulting tiers.

    Domain deduplication: multiple sources from the same root domain count as one
    for threshold purposes (e.g. three CBS articles = one unique source). All sources
    remain in the returned list for UI display.

    Returns ProcessedSources(sources_data, derived, has_independent_qualifying,
             independent_secondary_verifying, verifying_tiers, verifying, debunking).
    - has_independent_qualifying: True when ≥1 independent primary/secondary source
      passes the relevance threshold.
    - verifying / debunking: ThresholdCount per side (independent + soft state sources after
      relevance filter, institution-slot dedup and wire-agency dedup) — the input of
      rating.apply_threshold_caps / threshold_met (THE RULE, symmetric for VERIFIED and DEBUNKED).
    - verifying_tiers / independent_secondary_verifying: kept for logging, the consensus
      tiebreak and the display.
    """
    if sources_raw is None:
        sources_raw = []
    if isinstance(sources_raw, str):
        # Guard: model occasionally returns sources as a JSON-encoded string instead
        # of a parsed array, which would cause character-level iteration below.
        try:
            sources_raw = json.loads(sources_raw)
        except (json.JSONDecodeError, ValueError):
            logger.warning("_process_sources: could not parse sources JSON string; treating as empty.")
            sources_raw = []

    coerced: list[dict] = []
    for s in sources_raw[:MAX_SOURCES]:
        if isinstance(s, dict):
            coerced.append(s)
        elif isinstance(s, str) and s.strip():
            logger.warning("_process_sources: coercing string URL %r to minimal source dict", s)
            coerced.append({
                "url": s, "title": s, "tier": "secondary",
                "is_independent": True, "relevance_score": 0.6,
            })
        else:
            logger.warning("_process_sources: dropping unrecognised source item %r", s)
    sources_data = [ev for ev in (evaluate_source(src) for src in coerced) if ev is not None]
    logger.debug("_process_sources: %d raw → %d evaluated", len(sources_raw), len(sources_data))

    # Domain dedup and agency cascade dedup compose independently — see engine.py comments.
    seen_domains: set[str] = set()
    strong_domains = _strong_source_domains(sources_data)
    seen_agencies: set[tuple[bool, str]] = set()
    agency_skip_count: dict[str, int] = {}
    verifying_tiers: list[SourceTier] = []
    debunking_tiers: list[SourceTier] = []
    side_quality: dict[bool, list[int]] = {True: [0, 0], False: [0, 0]}
    has_independent_qualifying = False
    independent_secondary_verifying_count = 0
    side_counts = {True: {"independent": 0, "soft_state": 0, "neutral": 0},
                   False: {"independent": 0, "soft_state": 0, "neutral": 0}}

    # Count independent sources before neutral ones (stable sort): a neutral source must
    # never take a dedup place (wire agency, institution slot) ahead of an independent one,
    # so the result does not depend on the order in which the model listed its sources.
    _count_order = sorted(sources_data, key=lambda s: s.get("is_independent") == "neutral")
    for src in _count_order:
        if float(src.get("relevance_score", 0.0)) < MIN_RELEVANCE_SCORE:
            continue
        domain = institution_slot(src.get("url", ""))
        try:
            tier = SourceTier(src["tier"])
        except (KeyError, ValueError):
            tier = SourceTier.TERTIARY
        # Tertiary source of a domain that also has a primary/secondary source → ignored.
        if tier is SourceTier.TERTIARY and domain and domain in strong_domains:
            logger.warning(
                "[TERTIARY-SKIP] url=%r: tertiary; domain '%s' has a primary/secondary source — ignored.",
                src.get("url", ""), domain,
            )
            continue
        if domain:
            if domain in seen_domains:
                continue
            seen_domains.add(domain)
        is_indep = independence_bool(src.get("is_independent", True))
        supports = src.get("supports_claim", False)
        orig_tier = tier
        if not is_indep and tier is SourceTier.PRIMARY:
            tier = SourceTier.SECONDARY
        if is_indep and tier is SourceTier.SECONDARY:
            # Agency cascade dedup (both sides, symmetric): reprints of the same wire story count once.
            _agency = detect_wire_agency(src.get("title", ""), src.get("excerpt", ""))
            if _agency:
                if (bool(supports), _agency) in seen_agencies:
                    agency_skip_count[_agency] = agency_skip_count.get(_agency, 0) + 1
                    continue
                seen_agencies.add((bool(supports), _agency))
        if (is_indep and src.get("is_independent") != "neutral"
                and tier in (SourceTier.PRIMARY, SourceTier.SECONDARY)):
            has_independent_qualifying = True
        if supports and is_indep and tier is SourceTier.SECONDARY:
            independent_secondary_verifying_count += 1
        if (is_indep and src.get("is_independent") != "neutral"
                and orig_tier in (SourceTier.PRIMARY, SourceTier.SECONDARY)):
            side_quality[bool(supports)][0 if orig_tier is SourceTier.PRIMARY else 1] += 1
        if orig_tier in (SourceTier.PRIMARY, SourceTier.SECONDARY):
            _side = side_counts[bool(supports)]
            if src.get("is_independent") == "neutral":
                _side["neutral"] += 1   # shared extra place with soft state sources
            elif is_indep:
                _side["independent"] += 1
            elif is_soft_state_source(src):
                _side["soft_state"] += 1
        (verifying_tiers if supports else debunking_tiers).append(tier)

    for _agency, _n_skipped in agency_skip_count.items():
        logger.warning("[AGENCY-DEDUP] agency=%s collapsed=%d", _agency, _n_skipped + 1)

    verifying_count = ThresholdCount(**side_counts[True])
    debunking_count = ThresholdCount(**side_counts[False])
    derived = derive_rating(EvidenceSummary(
        verifying_tiers=verifying_tiers,
        debunking_tiers=debunking_tiers,
        has_independent_qualifying_source=has_independent_qualifying,
        verifying=verifying_count,
        debunking=debunking_count,
    ))
    return ProcessedSources(sources_data, derived, has_independent_qualifying,
                            independent_secondary_verifying_count, verifying_tiers,
                            verifying_count, debunking_count,
                            tuple(side_quality[True]), tuple(side_quality[False]))


def _log_threshold_cap(claim_id: str, leg: str, cap: str, verifying: ThresholdCount,
                       debunking: ThresholdCount) -> None:
    logger.warning(
        "[THRESHOLD-CAP] claim %s (%s): %s (verifying independent=%d soft_state=%d neutral=%d "
        "counted=%d; debunking independent=%d soft_state=%d neutral=%d counted=%d; need %d).",
        claim_id, leg, cap,
        verifying.independent, verifying.soft_state, verifying.neutral, counted_sources(verifying),
        debunking.independent, debunking.soft_state, debunking.neutral, counted_sources(debunking),
        MIN_VERIFIED_SOURCES,
    )


def _rating_from_data(data: dict, derived: EpistemicRating, claim_id: str) -> EpistemicRating:
    """Resolve model-explicit rating with fallback to derived, matching engine.py logic."""
    raw = data.get("rating")
    if not raw:
        return derived
    try:
        return EpistemicRating(raw)
    except ValueError:
        logger.warning(
            "Model returned unknown rating %r for claim %s; using derived rating %s.",
            raw, claim_id, derived,
        )
        return derived


# ── Public entry point ────────────────────────────────────────────────────────

@dataclass
class ConsensusResult:
    """Intermediate result before DB write; useful for callers that don't need persistence."""
    claude_rating: EpistemicRating
    claude_rationale: str
    mistral_rating: EpistemicRating | None
    mistral_rationale: str | None
    consensus_rating: EpistemicRating
    models_agree: bool | None


def analyze_claim_with_consensus(claim_id: str, session, user_language: str | None = None) -> Judgment:
    """
    Full consensus pipeline: Claude (Phase 1 + Phase 2) + Mistral (Brave Phase 1 + Phase 2).

    All DB writes are deferred until the pipeline completes successfully — the same
    atomicity guarantee as engine.analyze_claim().

    Falls back to Claude-only (models_agree=None) when:
      - MISTRAL_API_KEY is not configured
      - Mistral's Phase 2 raises any exception

    Mistral's Phase 1 falls back to Claude's findings when:
      - BRAVE_API_KEY is not configured
      - The Brave Search request fails
    """
    claim = session.get(Claim, claim_id)
    if claim is None:
        raise ValueError(f"Claim {claim_id} not found")

    claude_client = _get_client()

    # Resolve claim language first — gates need lang_name for localized messages.
    from backend.analysis.engine import _resolve_ui_language, _check_off_topic
    if user_language:
        lang_name = _resolve_ui_language(user_language)
    else:
        lang_name = _detect_language(claim.text)

    # ── Pre-flight specificity gate ───────────────────────────────────────────
    is_specific, vague_rationale = _check_specificity(claude_client, claim.text, lang_name)
    if not is_specific:
        judgment = Judgment(
            claim_id=claim_id,
            rating=EpistemicRating.MISSING,
            rationale=vague_rationale,
            analyst=_CLAUDE_MODEL,
            is_active=True,
            model_claude=_CLAUDE_MODEL,
            registry_version=_get_registry_version(),
            prompt_version=RULE_VERSION,
        )
        _deactivate_prior_judgments(session, claim_id)
        session.add(judgment)
        session.commit()
        session.refresh(judgment)
        return judgment

    # ── Pre-flight off-topic gate ─────────────────────────────────────────────
    is_on_topic, off_topic_rationale = _check_off_topic(claude_client, claim.text, lang_name)
    if not is_on_topic:
        judgment = Judgment(
            claim_id=claim_id,
            rating=EpistemicRating.MISSING,
            rationale=off_topic_rationale,
            analyst=_CLAUDE_MODEL,
            is_active=True,
            model_claude=_CLAUDE_MODEL,
            registry_version=_get_registry_version(),
            prompt_version=RULE_VERSION,
        )
        _deactivate_prior_judgments(session, claim_id)
        session.add(judgment)
        session.commit()
        session.refresh(judgment)
        return judgment
    lang_instruction = _build_lang_instruction(lang_name)
    if lang_instruction:
        logger.debug("Claim language: %s.", lang_name)
    # Mistral requires an explicit language instruction for every language including English.
    # Claude defaults to English when no instruction is given; Mistral follows the claim's
    # natural language instead, producing German output for German claims on an English UI.
    mistral_lang_instruction = (
        f"IMPORTANT: The user's interface language is {lang_name}. "
        f"Write your entire response — rationale, all labels, all text — in {lang_name}, "
        f"regardless of what language the claim itself is written in."
    )

    # ── Phase 2: parallel judgment ────────────────────────────────────────────
    # Phase 1 (web search) now runs inside each model's helper so that an empty
    # search can raise and drop only that model's leg — symmetric with Stage B.
    mistral_available = bool(settings.mistral_api_key)
    logger.info("mistral_available: %s", mistral_available)

    claude_data: dict | None = None
    mistral_data: dict | None = None

    if mistral_available:
        # Do NOT use `with ThreadPoolExecutor(...) as executor` here.
        # The context manager calls shutdown(wait=True) on exit, which blocks until
        # every submitted thread finishes.  If a thread hangs (no HTTP timeout on
        # the SDK call), the background task would block forever and the poll
        # endpoint would never find a completed judgment.
        # shutdown(wait=False) lets threads run to natural completion without
        # blocking the main pipeline.
        executor = ThreadPoolExecutor(max_workers=2)
        try:
            # Both helpers run Phase 1 (search) + Phase 2 (judgment) independently.
            # Either can raise (empty search or failure) → drops only that leg.
            claude_future = executor.submit(
                _claude_search_and_judge, claim.text, lang_instruction
            )
            mistral_future = executor.submit(
                _mistral_search_and_judge, claim.text, mistral_lang_instruction
            )
            try:
                claude_data = claude_future.result(timeout=90)
            except FuturesTimeoutError:
                logger.warning(
                    "[SINGLE-MODEL] Claude timed out for claim %s; Mistral may decide alone.",
                    claim_id,
                )
            except Exception as exc:
                logger.warning(
                    "[SINGLE-MODEL] Claude failed for claim %s (%s); Mistral may decide alone.",
                    claim_id, exc,
                )
            try:
                mistral_data = mistral_future.result(timeout=90)
            except FuturesTimeoutError:
                logger.warning(
                    "Mistral Phase 2 timed out for claim %s; proceeding with Claude-only result.",
                    claim_id,
                )
            except Exception as exc:
                logger.warning(
                    "Mistral Phase 2 failed for claim %s (%s); proceeding without consensus.",
                    claim_id, exc,
                )
        finally:
            executor.shutdown(wait=False)
    else:
        logger.info("MISTRAL_API_KEY not set; running single-engine (Claude-only) analysis.")
        try:
            claude_data = _claude_search_and_judge(claim.text, lang_instruction)
        except Exception as exc:
            logger.warning(
                "[SINGLE-MODEL] Claude failed for claim %s (%s).",
                claim_id, exc,
            )

    # ── Symmetric resolution: handle dropped legs ─────────────────────────────

    _VALID_LEANINGS = {"left", "right", "none"}

    def _safe_leaning(data: dict | None) -> str:
        raw = (data or {}).get("political_leaning", "none")
        return raw if raw in _VALID_LEANINGS else "none"

    if claude_data is None and mistral_data is None:
        logger.warning(
            "[SINGLE-MODEL] Both Claude and Mistral produced no data for claim %s → MISSING.",
            claim_id,
        )
        judgment = Judgment(
            claim_id=claim_id,
            rating=EpistemicRating.MISSING,
            rationale=_get_no_search_results_message(lang_name),
            analyst=_CLAUDE_MODEL,
            is_active=True,
            model_claude=None,
            registry_version=_get_registry_version(),
            prompt_version=RULE_VERSION,
        )
        _deactivate_prior_judgments(session, claim_id)
        session.add(judgment)
        session.commit()
        session.refresh(judgment)
        return judgment

    if claude_data is None:
        # Mistral-only path: Claude's search returned nothing or Claude failed.
        assert mistral_data is not None  # guaranteed by the both-None gate above
        logger.warning("[SINGLE-MODEL] Claude unavailable for claim %s; Mistral decides alone.", claim_id)
        (m_sources, m_derived, m_has_qualifying, m_indep_secondary, m_verifying_tiers,
         m_verifying, m_debunking, _, _) = _process_sources(mistral_data.get("sources") or [])
        _pending_judgment_id = str(uuid.uuid4())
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
                supports_claim=src.get("supports_claim", True),
            )
            for src in m_sources
            if src.get("url") or src.get("title")
        ]
        m_rating = _rating_from_data(mistral_data, m_derived, claim_id)
        m_rating, _cap = apply_threshold_caps(m_rating, m_verifying, m_debunking)
        if _cap:
            _log_threshold_cap(claim_id, "Mistral-only", _cap, m_verifying, m_debunking)
            if len(m_verifying_tiers) == 0:
                _raw_mistral = mistral_data.get("sources") or []
                logger.warning(
                    "[THRESHOLD-CAP-DETAIL] claim %s (Mistral-only): raw sources before evaluate_source() — %s",
                    claim_id,
                    [(s.get("url", ""), s.get("relevance_score")) for s in _raw_mistral if isinstance(s, dict)],
                )
        if not m_has_qualifying and m_rating in (EpistemicRating.VERIFIED, EpistemicRating.DEBUNKED):
            logger.warning(
                "claim %s: hard quality gate (Mistral-only) — no independent qualifying source; "
                "rating %s overridden to SPECULATIVE.",
                claim_id, m_rating,
            )
            m_rating = EpistemicRating.SPECULATIVE
        if not evaluated_sources and m_rating == EpistemicRating.SPECULATIVE:
            logger.warning(
                "claim %s: 0 sources (Mistral-only) — SPECULATIVE overridden to MISSING.", claim_id
            )
            m_rating = EpistemicRating.MISSING
        m_rationale = (mistral_data.get("rationale") or "") + "\n\n[RESOLUTION:consensus.single_model_mistral]"
        judgment = Judgment(
            id=_pending_judgment_id,
            claim_id=claim_id,
            rating=m_rating,
            rationale=m_rationale,
            analyst=_MISTRAL_MODEL,
            analyst_secondary=None,
            consensus_rating=m_rating,
            models_agree=None,
            is_active=True,
            political_leaning=_safe_leaning(mistral_data),
            model_claude=None,
            model_mistral=_MISTRAL_MODEL,
            registry_version=_get_registry_version(),
            prompt_version=RULE_VERSION,
            claude_rating=None,
            mistral_rating=m_rating.value,
        )
        session.add_all(evaluated_sources)
        _deactivate_prior_judgments(session, claim_id)
        session.add(judgment)
        session.commit()
        session.refresh(judgment)
        return judgment

    # ── Process Claude's sources and derive its rating ────────────────────────
    # (claude_data is guaranteed non-None beyond this point)
    (claude_sources, claude_derived, claude_has_qualifying, claude_indep_secondary_verifying,
     claude_verifying_tiers, claude_verifying, claude_debunking,
     claude_verifying_quality, claude_debunking_quality) = _process_sources(claude_data.get("sources") or [])

    # Pre-generate the consensus judgment ID so all source rows (both Claude's and
    # Mistral's) can reference it before the Judgment object is created.
    _pending_judgment_id = str(uuid.uuid4())

    # Persist EvaluatedSource objects IMMEDIATELY after _process_sources() returns —
    # before _rating_from_data(), before the Claude Hard Rule, before the consensus
    # Hard Rule, before any other logic that could raise and skip session.commit().
    no_url = sum(1 for s in claude_sources if not s.get("url"))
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
            supports_claim=src.get("supports_claim", True),
        )
        for src in claude_sources
        if src.get("url") or src.get("title")
    ]
    logger.warning("[DEBUG sources] claim_id=%s claude_sources_staged=%d", claim_id, len(evaluated_sources))

    claude_rating = _rating_from_data(claude_data, claude_derived, claim_id)

    # Threshold cap: enforce THE RULE on model-declared VERIFIED and DEBUNKED (Claude). Only caps downward.
    # claude_verifying / claude_debunking (ThresholdCount per side) come from _process_sources()
    # and are fully domain-dedup-aware — identical logic to engine.py and the Mistral cap.
    claude_rating, _cap = apply_threshold_caps(claude_rating, claude_verifying, claude_debunking)
    if _cap:
        _log_threshold_cap(claim_id, "Claude", _cap, claude_verifying, claude_debunking)
        if len(claude_verifying_tiers) == 0:
            _raw_claude = claude_data.get("sources") or []
            logger.warning(
                "[THRESHOLD-CAP-DETAIL] claim %s (Claude): raw sources before evaluate_source() — %s",
                claim_id,
                [(s.get("url", ""), s.get("relevance_score")) for s in _raw_claude if isinstance(s, dict)],
            )

    # Hard quality gate — cannot be overridden by model judgment.
    if not claude_has_qualifying and claude_rating in (EpistemicRating.VERIFIED, EpistemicRating.DEBUNKED):
        logger.warning(
            "claim %s: hard quality gate (Claude) — no independent qualifying source; "
            "rating %s overridden to SPECULATIVE.",
            claim_id, claude_rating,
        )
        claude_rating = EpistemicRating.SPECULATIVE
    claude_source_quality = _source_quality_score(claude_sources)

    # ── Extract Mistral's explicit rating and assess source quality ───────────
    mistral_rating: EpistemicRating | None = None
    mistral_rationale: str | None = None
    mistral_source_quality: tuple[int, int] = (0, 0)
    mistral_has_qualifying = False
    mistral_verifying = ThresholdCount()
    mistral_verifying_quality: tuple[int, int] = (0, 0)
    mistral_debunking_quality: tuple[int, int] = (0, 0)
    if mistral_data is not None:
        mistral_rationale = mistral_data.get("rationale", "")
        raw_mistral_rating = mistral_data.get("rating")
        if raw_mistral_rating:
            try:
                mistral_rating = EpistemicRating(raw_mistral_rating)
            except ValueError:
                logger.warning(
                    "Mistral returned unknown rating %r for claim %s; ignoring Mistral verdict.",
                    raw_mistral_rating, claim_id,
                )
        # Process Mistral's sources through _process_sources — identical to the Claude
        # path above.  This gives us mistral_has_qualifying for the hard quality
        # gate below, plus mistral_verifying / mistral_debunking for the
        # threshold cap, all with correct domain-dedup and independence rules applied.
        (mistral_sources_eval, _, mistral_has_qualifying, mistral_indep_secondary,
         mistral_verifying_tiers, mistral_verifying, mistral_debunking,
         mistral_verifying_quality, mistral_debunking_quality) = _process_sources(
            mistral_data.get("sources", [])
        )
        mistral_source_quality = _source_quality_score(mistral_sources_eval)

        # Threshold cap: enforce THE RULE on model-declared VERIFIED and DEBUNKED (Mistral). Only caps downward.
        if mistral_rating is not None:
            mistral_rating, _cap = apply_threshold_caps(mistral_rating, mistral_verifying, mistral_debunking)
        else:
            _cap = None
        if _cap:
            _log_threshold_cap(claim_id, "Mistral", _cap, mistral_verifying, mistral_debunking)
            if len(mistral_verifying_tiers) == 0:
                _raw_mistral = mistral_data.get("sources") or []
                logger.warning(
                    "[THRESHOLD-CAP-DETAIL] claim %s (Mistral): raw sources before evaluate_source() — %s",
                    claim_id,
                    [(s.get("url", ""), s.get("relevance_score")) for s in _raw_mistral if isinstance(s, dict)],
                )

        # Hard quality gate — identical logic to Claude's gate above.
        if not mistral_has_qualifying and mistral_rating in (EpistemicRating.VERIFIED, EpistemicRating.DEBUNKED):
            logger.warning(
                "claim %s: hard quality gate (Mistral) — no independent qualifying source; "
                "rating %s overridden to SPECULATIVE.",
                claim_id, mistral_rating,
            )
            mistral_rating = EpistemicRating.SPECULATIVE
        # Persist Mistral's sources alongside Claude's, deduped by URL.
        _seen_urls: set[str] = {es.url for es in evaluated_sources}
        _mistral_extra: list[EvaluatedSource] = []
        for _src in mistral_sources_eval:
            _url = _src.get("url") or _src.get("title") or ""
            if not _url or _url in _seen_urls:
                continue
            _seen_urls.add(_url)
            _mistral_extra.append(EvaluatedSource(
                claim_id=claim_id,
                judgment_id=_pending_judgment_id,
                url=_url,
                tier=SourceTier(_src.get("tier", "tertiary")),
                is_independent=independence_bool(_src.get("is_independent", True)),
                independence_label=independence_label(_src.get("is_independent", True)),
                affiliation_note=_src.get("affiliation_note"),
                relevance_score=max(0.0, min(1.0, float(_src.get("relevance_score") or 0.5))),
                excerpt=_src.get("excerpt"),
                supports_claim=_src.get("supports_claim", True),
            ))
        evaluated_sources.extend(_mistral_extra)
        logger.warning(
            "[DEBUG sources] claim_id=%s Mistral sources: raw=%d evaluated=%d added=%d (deduped, total now=%d)",
            claim_id,
            len(mistral_data.get("sources", [])),
            len(mistral_sources_eval),
            len(_mistral_extra),
            len(evaluated_sources),
        )

    logger.warning(
        "claim %s: staging %d EvaluatedSource object(s) with session.add_all() "
        "[consensus.py — Claude + Mistral combined, before consensus resolution]",
        claim_id, len(evaluated_sources),
    )
    session.add_all(evaluated_sources)

    # ── Consensus resolution ─────────────────────────────────────────────────
    consensus_rating, models_agree = _resolve_consensus(
        claude_rating, mistral_rating,
        claude_source_quality=claude_source_quality,
        mistral_source_quality=mistral_source_quality,
        claude_verifying_met=threshold_met(claude_verifying),
        mistral_verifying_met=mistral_data is not None and threshold_met(mistral_verifying),
        claude_polarity_quality=_own_side_quality(
            claude_rating, claude_verifying_quality, claude_debunking_quality),
        mistral_polarity_quality=_own_side_quality(
            mistral_rating, mistral_verifying_quality, mistral_debunking_quality),
    )

    # Hard quality gate on consensus — applied after resolution so neither model
    # nor the consensus logic can produce VERIFIED/DEBUNKED without an independent source.
    # The gate is evaluated over the union of both legs — the same source set the
    # tiebreak in _resolve_consensus() weighed. A consensus verdict carried by
    # Mistral's independent evidence must not be capped because Claude's leg was weak.
    if not (claude_has_qualifying or mistral_has_qualifying) and consensus_rating in (EpistemicRating.VERIFIED, EpistemicRating.DEBUNKED):
        logger.warning(
            "claim %s: hard quality gate (consensus) — no independent qualifying source "
            "on either leg (claude=%s mistral=%s); consensus rating %s overridden to SPECULATIVE.",
            claim_id, claude_has_qualifying, mistral_has_qualifying, consensus_rating,
        )
        consensus_rating = EpistemicRating.SPECULATIVE

    # 0-sources gate: mirrors engine.py — 0 combined sources + SPECULATIVE → MISSING
    zero_source_gate = False
    if not evaluated_sources and consensus_rating == EpistemicRating.SPECULATIVE:
        logger.warning(
            "claim %s: 0 combined sources — SPECULATIVE overridden to MISSING.",
            claim_id,
        )
        consensus_rating = EpistemicRating.MISSING
        zero_source_gate = True

    # Build a combined rationale that surfaces both verdicts when models disagree
    if models_agree is False:
        pair = {claude_rating, mistral_rating}
        if zero_source_gate:
            # The note must match the badge (MISSING), not the pre-gate SPECULATIVE.
            resolution_note = "[RESOLUTION:consensus.no_sources_missing]"
        elif pair == {EpistemicRating.DEBUNKED, EpistemicRating.MISSING}:
            resolution_note = "[RESOLUTION:consensus.debunked_beats_missing]"
        elif pair == {EpistemicRating.DEBUNKED, EpistemicRating.SPECULATIVE}:
            resolution_note = ("[RESOLUTION:consensus.debunked_beats_speculative]"
                               if consensus_rating is EpistemicRating.DEBUNKED
                               else "[RESOLUTION:consensus.debunked_conflict_missing]")
        elif pair == {EpistemicRating.VERIFIED, EpistemicRating.DEBUNKED}:
            # Polarity conflict: margin-met note when a winner was picked; MISSING otherwise
            # (strong evidence both ways). polarity_margin_not_met stays for judgments stored
            # before 2026-12-01, when this case resolved to SPECULATIVE.
            if consensus_rating == EpistemicRating.MISSING:
                resolution_note = "[RESOLUTION:consensus.polarity_conflict_missing]"
            else:
                resolution_note = "[RESOLUTION:consensus.polarity_margin_met]"
        elif (
            claude_source_quality > mistral_source_quality
            and consensus_rating == claude_rating
        ) or (
            mistral_source_quality > claude_source_quality
            and consensus_rating == mistral_rating
        ):
            winner = "claude" if consensus_rating == claude_rating else "mistral"
            resolution_note = f"[RESOLUTION:consensus.source_quality_{winner}]"
        else:
            resolution_note = "[RESOLUTION:consensus.disagreement]"
        rationale = (
            f"[Claude: {claude_rating.value.upper()}] {claude_data['rationale']}\n\n"
            f"[Mistral: {mistral_rating.value.upper()}] {mistral_rationale}\n\n"  # type: ignore[union-attr]
            f"{resolution_note}"
        )
    elif models_agree is None:
        # Claude-only: Mistral absent, timed out, found no sources, or failed.
        logger.warning("[SINGLE-MODEL] claim %s: Claude only (Mistral absent/failed).", claim_id)
        rationale = claude_data["rationale"] + "\n\n[RESOLUTION:consensus.single_model_claude]"
    else:
        # models_agree is True: both present and agreed.
        rationale = claude_data["rationale"]

    # ── Write consensus judgment ──────────────────────────────────────────────
    # (EvaluatedSource objects were already added to the session above, before
    # the Hard Rules — they are committed together with the judgment below.)

    # Use the winning model's political_leaning, mirroring the rating resolution:
    # - Mistral absent or both agreed → Claude's leaning (primary)
    # - Mistral won via source-quality tiebreaker → Mistral's leaning
    # - SPECULATIVE fallback (no clear winner) → Claude's leaning (default)
    mistral_won = (
        models_agree is False
        and mistral_data is not None
        and mistral_rating is not None
        and consensus_rating == mistral_rating
        and consensus_rating != claude_rating
    )
    political_leaning = _safe_leaning(mistral_data) if mistral_won else _safe_leaning(claude_data)

    judgment = Judgment(
        id=_pending_judgment_id,
        claim_id=claim_id,
        rating=consensus_rating,
        rationale=rationale,
        analyst=_CLAUDE_MODEL,
        analyst_secondary=_MISTRAL_MODEL if mistral_data is not None else None,
        consensus_rating=consensus_rating,
        models_agree=models_agree,
        is_active=True,
        political_leaning=political_leaning,
        model_claude=_CLAUDE_MODEL,
        model_mistral=_MISTRAL_MODEL if mistral_data is not None else None,
        registry_version=_get_registry_version(),
        prompt_version=RULE_VERSION,
        claude_rating=claude_rating.value,
        mistral_rating=mistral_rating.value if mistral_rating is not None else None,
    )

    logger.warning(
        "[DEBUG sources] claim_id=%s PRE-COMMIT: staged_sources=%d consensus=%s models_agree=%s",
        claim_id, len(evaluated_sources), consensus_rating, models_agree,
    )
    _deactivate_prior_judgments(session, claim_id)
    session.add(judgment)
    session.commit()
    _post_commit_count = session.execute(
        _sa_select(func.count()).select_from(EvaluatedSource).where(EvaluatedSource.claim_id == claim_id)
    ).scalar_one()
    logger.warning(
        "[DEBUG sources] claim_id=%s POST-COMMIT db_count=%d consensus=%s models_agree=%s",
        claim_id, _post_commit_count, consensus_rating, models_agree,
    )
    session.refresh(judgment)

    return judgment
