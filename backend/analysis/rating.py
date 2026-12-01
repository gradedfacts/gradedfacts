from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class EpistemicRating(str, Enum):
    VERIFIED = "verified"
    SPECULATIVE = "speculative"
    DEBUNKED = "debunked"
    MISSING = "missing"

    @property
    def color(self) -> str:
        return {
            EpistemicRating.VERIFIED: "green",
            EpistemicRating.SPECULATIVE: "yellow",
            EpistemicRating.DEBUNKED: "red",
            EpistemicRating.MISSING: "gray",
        }[self]

    @property
    def label(self) -> str:
        return self.value.capitalize()


class SourceTier(str, Enum):
    PRIMARY = "primary"      # Original data, official documents, direct statements
    SECONDARY = "secondary"  # Reporting that cites primary sources with attribution
    TERTIARY = "tertiary"    # Aggregations, summaries, opinion without independent verification


# Stored as Judgment.prompt_version. "2.0" = THE RULE of 2026-11-30 (independent threshold,
# symmetric DEBUNKED cap, soft/hard state sources). Judgments with an older value are shown
# with a note that they were rated under an earlier rule.
RULE_VERSION = "2.0"

# Minimum relevant sources before any verdict other than MISSING can be issued.
MIN_EVIDENCE_SOURCES = 2

# THE RULE (Marc decisions 2026-11-30, REGISTRY_GOVERNANCE §3.6): VERIFIED and — symmetrically —
# DEBUNKED each require this many COUNTED sources on their side.
MIN_VERIFIED_SOURCES = 3
# At most this many soft state sources (not independent, political_pressure_documented=False)
# may count, and only when at least MIN_INDEPENDENT_FOR_SOFT independent sources are present.
MAX_SOFT_STATE_SOURCES = 1
MIN_INDEPENDENT_FOR_SOFT = 2


@dataclass(frozen=True)
class ThresholdCount:
    """Sources on ONE side (verifying or debunking) after relevance filter and dedup.

    independent: registry-confirmed independent primary/secondary sources.
    soft_state:  not-independent state sources marked political_pressure_documented=False.
    neutral:     registry "neutral" primary/secondary sources (independence not confirmed;
                 never weighted as primary — see registries.apply_registry_override).
    soft_state and neutral share ONE extra place (Marc decision 2026-12-01).
    Hard state sources, other not-independent sources and tertiary sources are never counted.
    """
    independent: int = 0
    soft_state: int = 0
    neutral: int = 0


def counted_sources(count: ThresholdCount) -> int:
    """Sources that count toward the threshold: all independent ones plus at most ONE source
    from soft state and neutral sources together (shared extra place), and that one only
    alongside ≥2 independent sources."""
    extra = 0
    if count.independent >= MIN_INDEPENDENT_FOR_SOFT:
        extra = min(count.soft_state + count.neutral, MAX_SOFT_STATE_SOURCES)
    return count.independent + extra


def threshold_met(count: ThresholdCount) -> bool:
    """THE RULE, identical for VERIFIED (verifying side) and DEBUNKED (debunking side)."""
    return counted_sources(count) >= MIN_VERIFIED_SOURCES


def apply_threshold_caps(
    rating: "EpistemicRating", verifying: ThresholdCount, debunking: ThresholdCount,
) -> tuple["EpistemicRating", str | None]:
    """Cap a model-declared rating to what the counted sources support (downward only).

    VERIFIED below the threshold → SPECULATIVE (evidence supports the claim, not enough of it).
    DEBUNKED below the threshold → MISSING (evidence contradicts the claim, not enough of it;
    a contradicted claim must never be presented as plausible). Returns (rating, reason|None).
    """
    if rating is EpistemicRating.VERIFIED and not threshold_met(verifying):
        return EpistemicRating.SPECULATIVE, "VERIFIED→SPECULATIVE"
    if rating is EpistemicRating.DEBUNKED and not threshold_met(debunking):
        return EpistemicRating.MISSING, "DEBUNKED→MISSING"
    return rating, None


@dataclass(frozen=True)
class EvidenceSummary:
    """Aggregated sources passed to derive_rating."""
    verifying_tiers: list[SourceTier] = field(default_factory=list)
    debunking_tiers: list[SourceTier] = field(default_factory=list)
    # Hard quality gate: True when at least one independent primary/secondary source passes.
    has_independent_qualifying_source: bool = True
    verifying: ThresholdCount = field(default_factory=ThresholdCount)
    debunking: ThresholdCount = field(default_factory=ThresholdCount)


def derive_rating(evidence: EvidenceSummary) -> EpistemicRating:
    """
    Fallback rating when the model returns no usable rating. Same rule as the caps:

      1. Fewer than MIN_EVIDENCE_SOURCES relevant sources → MISSING.
      2. Debunking threshold met (and an independent source present) → DEBUNKED.
      3. Verifying threshold met (and an independent source present) → VERIFIED.
      4. Below both thresholds: more counted sources against than for → MISSING;
         any verifying source → SPECULATIVE; otherwise → MISSING.
    """
    total = len(evidence.verifying_tiers) + len(evidence.debunking_tiers)
    if total < MIN_EVIDENCE_SOURCES:
        return EpistemicRating.MISSING
    _qualifying = evidence.has_independent_qualifying_source
    if threshold_met(evidence.debunking):
        return EpistemicRating.DEBUNKED if _qualifying else EpistemicRating.SPECULATIVE
    if threshold_met(evidence.verifying):
        return EpistemicRating.VERIFIED if _qualifying else EpistemicRating.SPECULATIVE
    if counted_sources(evidence.debunking) > counted_sources(evidence.verifying):
        return EpistemicRating.MISSING
    if evidence.verifying_tiers:
        return EpistemicRating.SPECULATIVE
    return EpistemicRating.MISSING
