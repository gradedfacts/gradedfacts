"""Result page shows the persisted count (Marc 2026-12-12) instead of re-deriving the rule."""
import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from backend.analysis.rating import SourceTier
from backend.api import _split_counted_sources

ROOT = Path(__file__).resolve().parents[1]


def _src(url, tier="secondary", indep=True, rel=0.9, sup=True, cited=None, counted=None, reason=None):
    return SimpleNamespace(url=url, tier=SourceTier(tier), is_independent=indep, supports_claim=sup,
                           relevance_score=rel, independence_label="independent" if indep else "not_independent",
                           cited_by=cited, counted_for=counted, count_reason=reason)


def test_persisted_count_is_used_as_is():
    # A TASS reprint in zeit.de looks independent to the old re-derivation; the stored
    # count says it did not count — the stored count wins.
    srcs = [_src("https://www.reuters.com/a", cited="claude", counted="claude"),
            _src("https://www.zeit.de/b", cited="claude", reason="agency_not_countable|TASS"),
            _src("https://www.bbc.com/c", cited="claude,mistral", counted="mistral")]
    counted, rest = _split_counted_sources(srcs)
    assert [s.url for s in counted] == ["https://www.reuters.com/a", "https://www.bbc.com/c"]
    assert [s.url for s in rest] == ["https://www.zeit.de/b"]


def test_old_judgments_fall_back_to_re_derivation():
    srcs = [_src("https://www.reuters.com/a"), _src("https://www.x.example/b", tier="tertiary")]
    counted, rest = _split_counted_sources(srcs)
    assert [s.url for s in counted] == ["https://www.reuters.com/a"]


KEYS = ["reason_extra_needs_two", "reason_extra_place_taken", "reason_agency_not_countable",
        "reason_agency_conflict", "reason_already_counted", "reason_duplicate_url", "reason_not_counted", "counted_in"]


@pytest.mark.parametrize("loc", sorted(p.name for p in (ROOT / "frontend/locales").iterdir()))
def test_every_locale_has_the_reason_texts_with_their_placeholders(loc):
    d = json.loads((ROOT / "frontend/locales" / loc / "translation.json").read_text(encoding="utf-8"))["result"]
    for k in KEYS:
        assert d.get(k), (loc, k)
    for k in ("reason_agency_not_countable", "reason_agency_conflict", "reason_already_counted"):
        assert "{{param}}" in d[k], (loc, k)
    assert "{{legs}}" in d["counted_in"], loc


def test_template_has_a_badge_for_every_reason_code():
    html = (ROOT / "frontend/templates/partials/result.html").read_text(encoding="utf-8")
    eng = (ROOT / "backend/analysis/engine.py").read_text(encoding="utf-8")
    codes = set(re.findall(r'\("([a-z_]+)", ', eng)) & {
        "low_relevance", "tertiary", "not_independent", "agency_not_countable", "agency_conflict",
        "institution_conflict", "already_counted", "extra_place_taken", "extra_needs_two_independent",
        "not_counted"}
    for code in codes - {"tertiary"}:          # tertiary keeps the existing tier-based badge
        assert f"rcode == '{code}'" in html, code
    assert "rcode == 'duplicate_url'" in html
