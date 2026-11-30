"""Tertiary sources never count toward the rating threshold (Marc decision 2026-11-23).

Covers:
  - rating.py: counted_verifying / verified_threshold_met ignore tertiary
  - domain dedup: a tertiary source never takes the slot of a primary/secondary
    source of the same registrable domain, in either order — in BOTH pipelines
    (engine.py single-model path and consensus._process_sources)
"""
from unittest.mock import MagicMock, patch

from backend.analysis.rating import EpistemicRating, SourceTier, ThresholdCount, threshold_met

P, S, T = SourceTier.PRIMARY, SourceTier.SECONDARY, SourceTier.TERTIARY


def _src(url, tier, indep=True):
    return {"url": url, "title": "t", "excerpt": "", "tier": tier,
            "is_independent": indep, "relevance_score": 0.9, "supports_claim": True}


# Tertiary (wiki subdomain) + independent primary on the SAME registrable domain,
# plus two independent secondaries. Correct: P counts → 3 independent → VERIFIED.
# If the tertiary took the domain slot: only 2 counted → SPECULATIVE.
def _same_domain_sources(tertiary_first: bool):
    ter = _src("https://wiki.alpha.example/page", "tertiary")
    pri = _src("https://alpha.example/report", "primary")
    rest = [_src("https://beta.example/a", "secondary"),
            _src("https://gamma.example/a", "secondary")]
    return ([ter, pri] if tertiary_first else [pri, ter]) + rest


# ── rating.py ─────────────────────────────────────────────────────────────────

def test_threshold_needs_three_counted_sources():
    assert threshold_met(ThresholdCount(independent=3)) is True
    assert threshold_met(ThresholdCount(independent=2)) is False
    assert threshold_met(ThresholdCount(independent=2, soft_state=1)) is True
    assert threshold_met(ThresholdCount(independent=1, soft_state=2)) is False
    assert threshold_met(ThresholdCount(independent=2, soft_state=5)) is True   # max one soft counts


def test_primary_plus_tertiaries_not_enough_in_pipeline():
    # Eisenhower pattern (23.10.): 1 indep primary + tertiaries used to pass ≥3.
    res = _process([_src("https://alpha.example/r", "primary"),
                    _src("https://t1.example/a", "tertiary"), _src("https://t2.example/a", "tertiary")])
    assert res.verifying == ThresholdCount(independent=1) and threshold_met(res.verifying) is False


# ── engine.py (single-model path) ─────────────────────────────────────────────

def _run_engine(sources):
    """Same pattern as tests/test_agencies.py::_run_engine."""
    from backend.analysis import engine as eng
    from backend.db.models import Judgment

    judgment_data = {"rationale": "test", "rating": "verified", "sources": sources}
    mock_claim = MagicMock()
    mock_claim.text = "Test claim"
    mock_session = MagicMock()
    mock_session.get.return_value = mock_claim
    captured: dict = {}

    def fake_add(obj):
        if isinstance(obj, Judgment):
            captured["judgment"] = obj

    mock_session.add.side_effect = fake_add
    mock_session.add_all.side_effect = lambda objs: None
    with patch.object(eng, "_phase1_search", return_value="Source 1: f\nURL: https://example.com/t\nExcerpt: e."), \
         patch.object(eng, "_phase2_judgment", return_value=judgment_data), \
         patch.object(eng, "_get_client", return_value=MagicMock()), \
         patch("backend.analysis.engine.evaluate_source", side_effect=lambda src: src):
        eng.analyze_claim("claim-1", mock_session)
    return captured["judgment"]


def test_engine_tertiary_first_does_not_block_primary_same_domain():
    assert _run_engine(_same_domain_sources(tertiary_first=True)).rating == EpistemicRating.VERIFIED


def test_engine_primary_first_same_result():
    assert _run_engine(_same_domain_sources(tertiary_first=False)).rating == EpistemicRating.VERIFIED


def test_engine_tertiary_filler_no_longer_reaches_verified():
    sources = [_src("https://alpha.example/r", "primary"),
               _src("https://t1.example/a", "tertiary"),
               _src("https://t2.example/a", "tertiary")]
    assert _run_engine(sources).rating == EpistemicRating.SPECULATIVE


# ── consensus._process_sources (Claude, Mistral and Mistral-only legs) ────────

def _process(sources):
    from backend.analysis import consensus as cons
    with patch("backend.analysis.consensus.evaluate_source", side_effect=lambda s: s):
        return cons._process_sources(sources)


def test_consensus_tertiary_first_does_not_block_primary_same_domain():
    res = _process(_same_domain_sources(tertiary_first=True))
    assert P in res.verifying_tiers and T not in res.verifying_tiers
    assert threshold_met(res.verifying) is True


def test_consensus_primary_first_same_result():
    res = _process(_same_domain_sources(tertiary_first=False))
    assert P in res.verifying_tiers and T not in res.verifying_tiers
    assert threshold_met(res.verifying) is True


def test_consensus_tertiary_filler_no_longer_reaches_verified():
    res = _process([
        _src("https://alpha.example/r", "primary"),
        _src("https://t1.example/a", "tertiary"),
        _src("https://t2.example/a", "tertiary"),
    ])
    assert threshold_met(res.verifying) is False


def test_strong_domain_helper_is_shared_object():
    from backend.analysis import consensus as cons, engine as eng
    assert cons._strong_source_domains is eng._strong_source_domains
