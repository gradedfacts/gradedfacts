"""Third review follow-ups (2026-12-01).

1. Polarity tiebreak weighs each leg only by the independent sources pointing in its own
   direction (VERIFIED: supporting, DEBUNKED: contradicting), with the same dedup as the
   threshold count. Before, contradicting and duplicate sources inflated the VERIFIED leg.
4. Zero-sources gate: resolution note matches the MISSING badge.
5. extract_domain / institution_slot accept FQDN hostnames with a trailing dot.
"""
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from backend.analysis import consensus as cons
from backend.analysis.rating import EpistemicRating as R
from tests.test_consensus import _run_consensus


@pytest.fixture
def raw_eval():
    # Take tier/independence as given: these tests exercise the counting logic, not the
    # registry (which reclassifies e.g. unregistered domains as tertiary).
    with patch.object(cons, "evaluate_source", lambda s: dict(s)):
        yield


def _src(url, tier, supports, indep=True):
    return {"url": url, "tier": tier, "is_independent": indep,
            "relevance_score": 0.9, "supports_claim": supports}


CLAUDE_VERIFIED = [  # 3 supporting primaries + 2 contradicting primaries (5 independent in total)
    _src("https://www.nature.com/a", "primary", True),
    _src("https://www.science.org/b", "primary", True),
    _src("https://www.thelancet.com/c", "primary", True),
    _src("https://www.bmj.com/d", "primary", False),
    _src("https://www.nejm.org/e", "primary", False),
]
MISTRAL_DEBUNKED = [  # 4 contradicting primaries
    _src("https://www.pnas.org/f", "primary", False),
    _src("https://www.cell.com/g", "primary", False),
    _src("https://jamanetwork.com/h", "primary", False),
    _src("https://www.annals.org/i", "primary", False),
]


def test_process_sources_reports_quality_per_side(raw_eval):
    res = cons._process_sources(CLAUDE_VERIFIED)
    assert res.verifying_quality == (3, 0)
    assert res.debunking_quality == (2, 0)


def test_process_sources_side_quality_dedups_institutions(raw_eval):
    dup = [_src("https://www.nature.com/a", "primary", True),
           _src("https://nature.com/other-article", "primary", True)]
    assert cons._process_sources(dup).verifying_quality == (1, 0)


def test_own_side_quality_helper():
    assert cons._own_side_quality(R.VERIFIED, (3, 1), (2, 0)) == (3, 1)
    assert cons._own_side_quality(R.DEBUNKED, (3, 1), (2, 0)) == (2, 0)
    assert cons._own_side_quality(R.SPECULATIVE, (3, 1), (2, 0)) is None


def test_polarity_uses_own_direction_quality():
    # Old behaviour: (5,0) vs (4,0) → VERIFIED wins. Own direction: (3,0) vs (4,0) → DEBUNKED.
    rating, agree = cons._resolve_consensus(
        R.VERIFIED, R.DEBUNKED,
        claude_source_quality=(5, 0), mistral_source_quality=(4, 0),
        claude_polarity_quality=(3, 0), mistral_polarity_quality=(4, 0),
    )
    assert (rating, agree) == (R.DEBUNKED, False)


def test_polarity_counter_sources_cannot_be_outweighed_by_contradicting_sources_end_to_end(raw_eval):
    claude_j = {"rationale": "Claude says verified.", "sources": CLAUDE_VERIFIED, "rating": "verified"}
    mistral_j = {"rationale": "Mistral says debunked.", "sources": MISTRAL_DEBUNKED, "rating": "debunked"}
    j, _ = _run_consensus(claude_j, mistral_j)
    assert j.rating == R.DEBUNKED
    assert "[RESOLUTION:consensus.polarity_margin_met]" in j.rationale


def test_non_polarity_tiebreak_unchanged():
    # polarity quality is ignored outside VERIFIED vs DEBUNKED
    rating, _ = cons._resolve_consensus(
        R.VERIFIED, R.SPECULATIVE,
        claude_source_quality=(2, 0), mistral_source_quality=(1, 0),
        claude_polarity_quality=(0, 0),
    )
    assert rating == R.VERIFIED


def test_zero_source_note_matches_missing_badge():
    src = open(cons.__file__, encoding="utf-8").read()
    assert "zero_source_gate = True" in src
    assert "[RESOLUTION:consensus.no_sources_missing]" in src
    root = Path(__file__).resolve().parents[1]
    for p in sorted(root.glob("frontend/locales/*/translation.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        assert d["trust"]["missing"] in d["consensus"]["no_sources_missing"], p


def test_extract_domain_and_slot_accept_trailing_dot():
    from backend.sources.evaluator import extract_domain, institution_slot
    assert extract_domain("https://www.bbc.co.uk./news") == "bbc.co.uk"
    assert extract_domain("https://reuters.com./x") == "reuters.com"
    assert institution_slot("https://www.reuters.com./x") == institution_slot("https://www.reuters.com/x")


def test_methodology_missing_text_no_unbacked_claim():
    root = Path(__file__).resolve().parents[1]
    en = json.loads((root / "frontend/locales/en/translation.json").read_text(encoding="utf-8"))["methodology"]
    assert "never shown as" not in en["rating_missing_p"]
    assert "opposite verdicts" in en["rating_missing_p"]
    # neutral rule replaced on 2026-12-01, see tests/test_neutral_sources.py
    assert "never weighted as primary" in en["independence_p3"]
