"""THE RULE of 2026-11-30 (Marc decisions; REGISTRY_GOVERNANCE §3.6), with the REAL registry.

VERIFIED and DEBUNKED (symmetric) each need ≥3 counted sources on their side:
  - independent (incl. "neutral") primary/secondary sources count;
  - at most ONE soft state source (political_pressure_documented=false) counts, only alongside ≥2 independent;
  - hard state sources, other not-independent sources and tertiary sources never count.
Below the threshold: VERIFIED → SPECULATIVE, DEBUNKED → MISSING.
Identical in the single-model engine path and in consensus._process_sources (all legs).
"""
from unittest.mock import MagicMock, patch

import pytest

from backend.analysis.rating import (
    EpistemicRating, ThresholdCount, apply_threshold_caps, counted_sources, threshold_met,
)

V, D, S, M = (EpistemicRating.VERIFIED, EpistemicRating.DEBUNKED,
              EpistemicRating.SPECULATIVE, EpistemicRating.MISSING)


def _src(url, tier, supports=True, indep=True):
    return {"url": url, "title": "t", "excerpt": "", "tier": tier, "is_independent": indep,
            "relevance_score": 0.9, "supports_claim": supports}


# ── rating.py ─────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("count,expected", [
    (ThresholdCount(3, 0), 3), (ThresholdCount(2, 0), 2), (ThresholdCount(2, 1), 3),
    (ThresholdCount(2, 4), 3), (ThresholdCount(1, 2), 1), (ThresholdCount(0, 3), 0),
])
def test_counted_sources(count, expected):
    assert counted_sources(count) == expected


def test_caps_are_symmetric():
    weak, strong = ThresholdCount(2, 0), ThresholdCount(3, 0)
    assert apply_threshold_caps(V, weak, strong) == (S, "VERIFIED→SPECULATIVE")
    assert apply_threshold_caps(D, strong, weak) == (M, "DEBUNKED→MISSING")
    assert apply_threshold_caps(V, strong, weak) == (V, None)
    assert apply_threshold_caps(D, weak, strong) == (D, None)
    assert apply_threshold_caps(S, weak, weak) == (S, None)
    assert apply_threshold_caps(M, weak, weak) == (M, None)


# ── consensus._process_sources with the real registry ─────────────────────────

def _process(sources):
    from backend.analysis import consensus as cons
    from backend.sources import evaluator as ev
    with patch.object(ev, "_track_unregistered_source", lambda *a, **k: None):
        return cons._process_sources(sources)


def test_soft_state_source_counts_once_with_two_independent():
    # UN founded 1945: two independent media + un.org (soft state source) → 3 counted
    res = _process([_src("https://www.reuters.com/a", "secondary"), _src("https://apnews.com/b", "secondary"),
                    _src("https://www.un.org/c", "primary")])
    assert res.verifying == ThresholdCount(independent=2, soft_state=1)
    assert threshold_met(res.verifying)


def test_case_x_one_independent_two_soft_is_not_enough():
    # BFS (independent) + SECO + admin.ch (both soft) → 1 counted
    res = _process([_src("https://www.bfs.admin.ch/a", "primary"), _src("https://www.seco.admin.ch/b", "primary"),
                    _src("https://www.admin.ch/c", "primary")])
    assert res.verifying == ThresholdCount(independent=1, soft_state=2)
    assert not threshold_met(res.verifying)


def test_hard_state_source_never_counts():
    res = _process([_src("https://www.reuters.com/a", "secondary"), _src("https://apnews.com/b", "secondary"),
                    _src("http://kremlin.ru/c", "primary")])
    assert res.verifying == ThresholdCount(independent=2, soft_state=0)
    assert not threshold_met(res.verifying)


def test_parliament_is_soft_state_source():
    res = _process([_src("https://www.bundestag.de/a", "primary")])
    assert res.verifying == ThresholdCount(independent=0, soft_state=1)


def test_non_state_not_independent_never_counts():
    # Fox News (not independent, not a state source) + two independent → 2 counted
    res = _process([_src("https://www.foxnews.com/a", "secondary"), _src("https://www.reuters.com/b", "secondary"),
                    _src("https://apnews.com/c", "secondary")])
    assert res.verifying == ThresholdCount(independent=2, soft_state=0)


def test_debunking_side_is_counted_symmetrically():
    # "The Federal Council has nine members": admin.ch + ch.ch (soft) against → 0 counted → not DEBUNKED
    res = _process([_src("https://www.admin.ch/a", "primary", supports=False),
                    _src("https://www.ch.ch/b", "primary", supports=False)])
    assert res.debunking == ThresholdCount(independent=0, soft_state=2)
    assert not threshold_met(res.debunking)


def test_wire_agency_dedup_applies_to_debunking_side_too():
    srcs = [{"url": f"https://paper-{c}.example/a", "title": "Meldung (dpa)", "excerpt": "", "tier": "secondary",
             "is_independent": True, "relevance_score": 0.9, "supports_claim": False} for c in "abc"]
    from backend.analysis import consensus as cons
    with patch("backend.analysis.consensus.evaluate_source", side_effect=lambda s: s):
        res = cons._process_sources(srcs)
    assert res.debunking.independent == 1


# ── engine.analyze_claim (single-model path) with the real registry ───────────

def _run_engine(sources, rating):
    from backend.analysis import engine as eng
    from backend.db.models import Judgment
    from backend.sources import evaluator as ev
    mock_claim = MagicMock(); mock_claim.text = "Test claim"
    mock_session = MagicMock(); mock_session.get.return_value = mock_claim
    captured: dict = {}
    mock_session.add.side_effect = lambda o: captured.__setitem__("j", o) if isinstance(o, Judgment) else None
    mock_session.add_all.side_effect = lambda objs: None
    data = {"rationale": "test", "rating": rating, "sources": sources}
    with patch.object(eng, "_phase1_search", return_value="Source 1: f\nURL: https://example.com/t\nExcerpt: e."), \
         patch.object(eng, "_phase2_judgment", return_value=data), \
         patch.object(eng, "_get_client", return_value=MagicMock()), \
         patch.object(ev, "_track_unregistered_source", lambda *a, **k: None):
        eng.analyze_claim("claim-1", mock_session)
    return captured["j"]


def test_engine_debunked_with_only_state_sources_becomes_missing():
    j = _run_engine([_src("https://www.admin.ch/a", "primary", supports=False),
                     _src("https://www.ch.ch/b", "primary", supports=False),
                     _src("https://en.wikipedia.org/wiki/X", "tertiary", supports=False)], "debunked")
    assert j.rating == M


def test_engine_debunked_with_three_independent_stays_debunked():
    j = _run_engine([_src("https://www.reuters.com/a", "secondary", supports=False),
                     _src("https://apnews.com/b", "secondary", supports=False),
                     _src("https://www.nzz.ch/c", "secondary", supports=False)], "debunked")
    assert j.rating == D


def test_engine_verified_two_independent_plus_soft_state():
    j = _run_engine([_src("https://www.reuters.com/a", "secondary"), _src("https://apnews.com/b", "secondary"),
                     _src("https://www.un.org/c", "primary")], "verified")
    assert j.rating == V


def test_engine_verified_with_hard_state_third_is_capped():
    j = _run_engine([_src("https://www.reuters.com/a", "secondary"), _src("https://apnews.com/b", "secondary"),
                     _src("http://kremlin.ru/c", "primary")], "verified")
    assert j.rating == S


# ── prompt states the same rule, once, for both models ────────────────────────

def test_prompt_states_symmetric_independent_threshold():
    from backend.analysis import consensus as cons
    from backend.analysis.engine import _SYSTEM_PROMPT
    assert cons._SYSTEM_PROMPT is _SYSTEM_PROMPT
    p = _SYSTEM_PROMPT
    assert "DEBUNKED requires exactly the same" in p
    assert "at most ONE not-independent official" in p
    assert "the claim → MISSING" in p
    assert "Actively seek Primary sources first: official statistics, government data" not in p
    assert "DEBUNKED requires ≥2" not in p
