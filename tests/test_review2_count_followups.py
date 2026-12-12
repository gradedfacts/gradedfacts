"""Review 2026-12-12 (7493b28/e797fcd): persisted count follow-ups."""
import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from backend.analysis.engine import _status_key, annotate_source_rows, count_sources
from backend.analysis.rating import SourceTier
from backend.api import _apply_live_registry, _split_counted_sources

ROOT = Path(__file__).resolve().parents[1]


def _s(url, sup=True, indep=True, tier="secondary", rel=0.9, **kw):
    d = {"url": url, "tier": tier, "is_independent": indep, "relevance_score": rel, "supports_claim": sup}
    d.update(kw)
    return d


def test_place_held_by_a_non_counting_page_gives_the_own_reason():
    # Two not-independent pages of one institution: neither counts, and the second is not
    # "already counted" (nothing of that institution counted).
    srcs = [_s("https://news.example.org/a", indep=False), _s("https://news.example.org/b", indep=False)]
    st = count_sources(srcs).status
    assert st[("https://news.example.org/a", True)] == ("not_independent", None)
    assert st[("https://news.example.org/b", True)] == ("not_independent", None)


def test_already_counted_stays_when_the_holder_counts():
    srcs = [_s("https://news.example.org/a"), _s("https://news.example.org/b")]
    st = count_sources(srcs).status
    assert sorted(v[0] for v in st.values()) == ["already_counted", "counted"]


def test_duplicate_status_goes_to_the_copy_the_merge_kept():
    low = _s("https://a.example.org/x", rel=0.3)
    high = _s("https://a.example.org/x", rel=0.9)
    rows = [SimpleNamespace(), SimpleNamespace()]
    annotate_source_rows(list(zip(rows, [low, high])), {"claude": count_sources([low, high]).status})
    assert rows[0].count_reason == "duplicate_url" and rows[0].counted_for is None
    assert rows[1].counted_for == "claude"


def test_source_without_url_is_keyed_by_title():
    assert _status_key({"title": "Report", "supports_claim": True}) == ("Report", True)
    assert _status_key({"url": "https://x.example/a", "title": "T"}) == ("https://x.example/a", False)


def test_legacy_rows_are_left_out_of_a_judgment_with_persisted_count():
    new = SimpleNamespace(url="https://a.example/1", cited_by="claude", counted_for="claude", count_reason=None)
    old = SimpleNamespace(url="https://b.example/2", cited_by=None, counted_for=None, count_reason=None)
    counted, rest = _split_counted_sources([new, old])
    assert counted == [new] and rest == []


def _row(url, tier, indep, label, cited="claude", in_registry=True):
    return SimpleNamespace(id=1, claim_id="c", url=url, relevance_score=0.9, excerpt=None, full_text_snapshot=None,
                           anonymous=False, anonymity_justification=None, fetched_at=None, supports_claim=True,
                           judgment_id="j", cited_by=cited, counted_for=cited, count_reason=None,
                           tier=SourceTier(tier), is_independent=indep, independence_label=label,
                           affiliation_note=None, in_registry=in_registry)


NI_SECONDARY = {"tier": "secondary", "is_independent": False, "affiliation_note": "state-funded"}


@pytest.fixture
def registry(monkeypatch):
    """Fixed registry entries instead of the live registry.json (review finding 7)."""
    entries = {}
    import backend.api as api
    monkeypatch.setattr(api, "lookup_source_all_registries", lambda url: entries.get(url))
    return entries


def test_stored_classification_is_shown_with_a_registry_change_note(registry):
    registry["https://b.example/x"] = NI_SECONDARY
    ns = _apply_live_registry(_row("https://b.example/x", "secondary", True, "independent"))
    assert ns.is_independent is True and ns.independence_label == "independent"
    assert ns.registry_now_label == "not_independent" and ns.registry_now_tier == "secondary"


def test_no_change_note_when_the_registry_agrees(registry):
    registry["https://b.example/x"] = NI_SECONDARY
    ns = _apply_live_registry(_row("https://b.example/x", "secondary", False, "not_independent"))
    assert not ns.registry_now_label


def test_old_rows_still_follow_the_live_registry(registry):
    registry["https://b.example/x"] = NI_SECONDARY
    ns = _apply_live_registry(_row("https://b.example/x", "secondary", True, "independent", cited=None))
    assert ns.is_independent is False


def test_removed_domain_gets_the_no_longer_registered_note(registry):
    ns = _apply_live_registry(_row("https://gone.example/x", "secondary", False, "not_independent"))
    assert ns.registry_now_label == "not_in_registry" and ns.is_independent is False


def test_never_registered_domain_stays_not_yet_reviewed(registry):
    row = _row("https://new.example/x", "tertiary", True, "independent", in_registry=False)
    assert _apply_live_registry(row) is row


def test_registered_after_the_analysis_is_still_not_yet_reviewed_with_a_note(registry):
    registry["https://new.example/x"] = NI_SECONDARY
    ns = _apply_live_registry(_row("https://new.example/x", "tertiary", True, "independent", in_registry=False))
    assert ns.is_unverified is True and ns.tier is SourceTier.TERTIARY
    assert ns.registry_now_tier == "secondary"


def test_rows_record_whether_the_domain_was_registered():
    srcs = [_s("https://www.reuters.com/a"), _s("https://unregistered-xyz.example/a")]
    rows = [SimpleNamespace(), SimpleNamespace()]
    annotate_source_rows(list(zip(rows, srcs)), {"claude": count_sources(srcs).status})
    assert rows[0].in_registry is True and rows[1].in_registry is False


def test_mistral_extras_store_the_copy_the_count_keeps():
    from backend.analysis.consensus import pick_mistral_extras
    low = _s("https://a.example.org/x", rel=0.3)
    high = _s("https://a.example.org/x", rel=0.9)
    other_side = _s("https://a.example.org/x", sup=False)
    seen = {("https://claude.example/y", True)}
    picked = pick_mistral_extras([low, high, other_side, _s("https://claude.example/y")], seen)
    assert picked == [high, other_side]
    assert ("https://a.example.org/x", True) in seen and ("https://a.example.org/x", False) in seen


def test_template_options_are_json_encoded():
    html = (ROOT / "frontend/templates/partials/result.html").read_text(encoding="utf-8")
    assert "data-i18n-options='{\"" not in html
    assert "rcode == 'tertiary'" in html
    assert "counts as 1 source" not in html
    base = (ROOT / "frontend/templates/base.html").read_text(encoding="utf-8")
    assert re.search(r"try \{ opts = JSON\.parse\(optStr\); \} catch", base)


def test_new_keys_in_every_locale():
    for loc in (ROOT / "frontend/locales").iterdir():
        d = json.loads((loc / "translation.json").read_text(encoding="utf-8"))["result"]
        assert "{{count}}" in d["group_note"], loc.name
        assert d["registry_updated"], loc.name
        assert d["reason_duplicate_url"], loc.name
        assert d["registry_not_listed"], loc.name


def test_mistral_sources_without_url_are_not_merged():
    from backend.analysis.consensus import pick_mistral_extras
    a = {"title": "Report", "tier": "tertiary", "supports_claim": True}
    b = {"title": "Report", "tier": "tertiary", "supports_claim": True, "excerpt": "other"}
    assert pick_mistral_extras([a, b], set()) == [a, b]
