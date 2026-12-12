"""Review 2026-12-12 (7493b28/e797fcd): persisted count follow-ups."""
import json
import re
from pathlib import Path
from types import SimpleNamespace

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


def _row(url, tier, indep, label, cited="claude"):
    return SimpleNamespace(id=1, claim_id="c", url=url, relevance_score=0.9, excerpt=None, full_text_snapshot=None,
                           anonymous=False, anonymity_justification=None, fetched_at=None, supports_claim=True,
                           judgment_id="j", cited_by=cited, counted_for=cited, count_reason=None,
                           tier=SourceTier(tier), is_independent=indep, independence_label=label,
                           affiliation_note=None)


def test_stored_classification_is_shown_with_a_registry_change_note():
    # dw.com is now not independent (2026-12-12); a row analysed as independent keeps that
    # and gets the current classification as a note.
    ns = _apply_live_registry(_row("https://www.dw.com/en/x", "secondary", True, "independent"))
    assert ns.is_independent is True and ns.independence_label == "independent"
    assert ns.registry_now_label == "not_independent"


def test_no_change_note_when_the_registry_agrees():
    ns = _apply_live_registry(_row("https://www.dw.com/en/x", "secondary", False, "not_independent"))
    assert not getattr(ns, "registry_now_tier", None)


def test_old_rows_still_follow_the_live_registry():
    ns = _apply_live_registry(_row("https://www.dw.com/en/x", "secondary", True, "independent", cited=None))
    assert ns.is_independent is False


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
