"""Neutral registry sources (Marc decision 2026-12-01).

- never weighted as primary (a neutral primary entry is treated as secondary);
- share ONE extra place with soft state sources: at most one source from both groups
  together counts, and only alongside >=2 independent sources;
- not counted in the consensus source-quality comparison and not a qualifying source
  for the hard quality gate.
"""
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from backend.analysis import consensus as cons
from backend.analysis.rating import ThresholdCount, counted_sources, threshold_met


def test_neutral_alone_never_meets_threshold():
    assert counted_sources(ThresholdCount(independent=0, neutral=5)) == 0
    assert counted_sources(ThresholdCount(independent=1, neutral=5)) == 1
    assert not threshold_met(ThresholdCount(independent=1, neutral=5))


def test_one_neutral_completes_two_independent():
    assert threshold_met(ThresholdCount(independent=2, neutral=1))
    assert counted_sources(ThresholdCount(independent=2, neutral=3)) == 3


def test_neutral_and_soft_state_share_one_place():
    assert counted_sources(ThresholdCount(independent=2, soft_state=1, neutral=1)) == 3
    assert counted_sources(ThresholdCount(independent=3, soft_state=2, neutral=2)) == 4
    assert not threshold_met(ThresholdCount(independent=1, soft_state=1, neutral=1))


def test_registry_neutral_primary_is_treated_as_secondary():
    from backend.sources import registries as reg
    entry = {"domain": "example-neutral.org", "is_independent": "neutral", "tier": "primary"}
    with patch.object(reg, "lookup_source_all_registries", return_value=entry):
        out = reg.apply_registry_override({"url": "https://example-neutral.org/x", "tier": "primary"})
    assert out["tier"] == "secondary" and out["is_independent"] == "neutral"


def test_no_registry_entry_is_neutral_primary_after_override():
    from backend.sources import registries as reg
    data = json.loads((Path(reg.__file__).parent / "registry.json").read_text(encoding="utf-8"))
    for e in data["sources"]:
        if e.get("is_independent") == "neutral" and e.get("tier") == "primary":
            out = reg.apply_registry_override({"url": "https://" + e["domain"] + "/x"})
            assert out["tier"] == "secondary", e["domain"]


@pytest.fixture
def raw_eval():
    with patch.object(cons, "evaluate_source", lambda s: dict(s)):
        yield


def _s(url, tier, supports, indep):
    return {"url": url, "tier": tier, "is_independent": indep,
            "relevance_score": 0.9, "supports_claim": supports}


def test_process_sources_counts_neutral_separately(raw_eval):
    srcs = [_s("https://a-indep.org/1", "secondary", True, True),
            _s("https://b-indep.org/2", "secondary", True, True),
            _s("https://c-neutral.org/3", "secondary", True, "neutral"),
            _s("https://d-neutral.org/4", "secondary", True, "neutral")]
    res = cons._process_sources(srcs)
    assert res.verifying == ThresholdCount(independent=2, soft_state=0, neutral=2)
    assert threshold_met(res.verifying)            # 2 independent + 1 neutral
    assert res.verifying_quality == (0, 2)          # neutral not in the polarity quality


def test_neutral_only_is_not_a_qualifying_source(raw_eval):
    res = cons._process_sources([_s("https://c-neutral.org/3", "secondary", True, "neutral")])
    assert res.has_independent_qualifying is False


def test_source_quality_ignores_neutral(raw_eval):
    # The consensus quality comparison uses the shared count's quality (neutral excluded).
    srcs = [_s("https://a.org", "secondary", True, True),
            _s("https://b.org", "secondary", True, "neutral")]
    res = cons._process_sources(srcs)
    assert tuple(v + d for v, d in zip(res.verifying_quality, res.debunking_quality)) == (0, 1)


def _row(url, label, supports=True, indep=True):
    return SimpleNamespace(url=url, tier=SimpleNamespace(value="secondary"), relevance_score=0.9,
                           supports_claim=supports, is_independent=indep, independence_label=label)


def test_display_neutral_shares_extra_place():
    from backend.api import _split_counted_sources
    rows = [_row("https://a-indep.org", "independent"), _row("https://b-indep.org", "independent"),
            _row("https://c-neutral.org", "neutral"), _row("https://d-neutral.org", "neutral")]
    with patch("backend.sources.registries.lookup_source_all_registries", return_value=None):
        counted, rest = _split_counted_sources(rows)
    assert [r.url for r in counted] == ["https://a-indep.org", "https://b-indep.org", "https://c-neutral.org"]
    assert [r.url for r in rest] == ["https://d-neutral.org"]


def test_display_neutral_not_counted_without_two_independent():
    from backend.api import _split_counted_sources
    rows = [_row("https://a-indep.org", "independent"), _row("https://c-neutral.org", "neutral")]
    with patch("backend.sources.registries.lookup_source_all_registries", return_value=None):
        counted, rest = _split_counted_sources(rows)
    assert [r.url for r in rest] == ["https://c-neutral.org"]


def test_locales_have_extra_slot_reason_and_rule_text():
    root = Path(__file__).resolve().parents[1]
    for p in sorted(root.glob("frontend/locales/*/translation.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        assert d["result"]["reason_extra_slot"], p
    en = json.loads((root / "frontend/locales/en/translation.json").read_text(encoding="utf-8"))
    assert "neutral are treated as independent" not in en["methodology"]["independence_p3"]
    assert "never weighted as primary" in en["methodology"]["independence_p3"]
    assert "rated neutral" in en["methodology"]["rule3"]


# ── Review 5 (2026-12-01): order independence, render-time tier ────────────────

def _agency_set():
    x = dict(_s("https://x-indep.org/1", "secondary", True, True), excerpt="Berlin (Reuters) - report")
    y = _s("https://y-indep.org/2", "secondary", True, True)
    n = dict(_s("https://n-neutral.org/3", "secondary", True, "neutral"), excerpt="Berlin (Reuters) - report")
    m = _s("https://m-neutral.org/4", "secondary", True, "neutral")
    return x, y, n, m


@pytest.mark.parametrize("order", [(0, 1, 2, 3), (2, 0, 1, 3), (2, 3, 0, 1), (3, 2, 1, 0)])
def test_consensus_result_independent_of_source_order(raw_eval, order):
    srcs = _agency_set()
    res = cons._process_sources([srcs[i] for i in order])
    # the independent Reuters reprint keeps its place; the neutral reprint is the duplicate
    assert res.verifying == ThresholdCount(independent=2, soft_state=0, neutral=1)
    assert threshold_met(res.verifying)


@pytest.mark.parametrize("order", [(0, 1, 2, 3), (2, 3, 0, 1)])
def test_engine_result_independent_of_source_order(order):
    from backend.analysis import engine
    src = open(engine.__file__, encoding="utf-8").read()
    # superseded by tests/test_counting_shared.py (shared count_sources, behavioural tests)
    assert '_c = count_sources(sources_data, claim_id=claim_id, leg=" (engine)")' in src


def test_live_registry_view_never_shows_neutral_primary():
    from backend import api
    entry = {"domain": "example-neutral.org", "is_independent": "neutral", "tier": "primary"}
    row = SimpleNamespace(url="https://example-neutral.org/x", tier=None, relevance_score=0.9,
                          supports_claim=True, is_independent=True, independence_label="neutral",
                          affiliation_note=None, is_unverified=False, id=1, excerpt=None, title=None)
    with patch.object(api, "lookup_source_all_registries", return_value=entry):
        view = api._apply_live_registry(row)
    assert view.tier.value == "secondary"


def test_methodology_names_neutral_in_all_threshold_texts():
    root = Path(__file__).resolve().parents[1]
    en = json.loads((root / "frontend/locales/en/translation.json").read_text(encoding="utf-8"))["methodology"]
    for k in ("rating_verified_p", "rating_debunked_p", "rule9", "rule3", "independence_p3"):
        assert "neutral" in en[k], k
    assert "The only exception" not in en["independence_p3"]
