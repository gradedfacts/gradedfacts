"""Result page shows only sources that can enter the rating as 'counted';
tertiary and low-relevance sources are listed separately as 'not counted' (2026-11-30)."""
import datetime
import types

from backend import api
from backend.analysis.rating import EpistemicRating, SourceTier


def _src(i, url, tier, indep=True, rel=0.9, unverified=False):
    return types.SimpleNamespace(
        id=f"s{i}", url=url, tier=SourceTier(tier), is_independent=indep,
        independence_label="independent" if indep is True else ("neutral" if indep == "neutral" else "not_independent"),
        relevance_score=rel, excerpt="e", affiliation_note=None, is_unverified=unverified)


def test_counts_for_rating_rules():
    assert api._counts_for_rating(_src(1, "https://a.example", "primary")) is True
    assert api._counts_for_rating(_src(2, "https://b.example", "secondary", indep=False)) is True
    assert api._counts_for_rating(_src(3, "https://c.example", "tertiary", indep="neutral")) is False
    assert api._counts_for_rating(_src(4, "https://d.example", "primary", rel=0.5)) is False
    assert api._counts_for_rating(_src(5, "https://e.example", "secondary", rel=0.6)) is True


def _render(sources):
    srt = api._sort_sources(sources)
    counted = [s for s in srt if api._counts_for_rating(s)]
    not_counted = [s for s in srt if not api._counts_for_rating(s)]
    j = types.SimpleNamespace(
        id="j1", rating=EpistemicRating.SPECULATIVE, consensus_rating=EpistemicRating.SPECULATIVE,
        rationale="r", models_agree=True, claude_rating="speculative", mistral_rating="speculative",
        political_leaning="none", created_at=datetime.datetime(2026, 11, 30), is_active=True,
        revision=None, analyst="a", analyst_secondary="b", symmetry_report=None,
        model_claude="a", model_mistral="b", claim_id="c1")
    return api.templates.env.get_template("partials/result.html").render(
        request=None, claim_text="x", judgment=j, sources=counted,
        grouped_sources=api._group_sources_by_domain(counted), not_counted_sources=not_counted,
        judgments=[j], lang="en", symmetry_counts={"left": 0, "right": 0, "none": 0})


def test_counts_shown_exclude_tertiary():
    html = _render([
        _src(1, "https://archives.example/x", "primary"),
        _src(2, "https://paper.example/x", "secondary"),
        _src(3, "https://wiki.example/x", "tertiary", indep="neutral"),
        _src(4, "https://blog.example/x", "tertiary", indep="neutral", unverified=True),
    ])
    assert "Evidence counted in the rating (2)" in html
    assert "Sources counted in the rating (2)" in html
    assert "not counted (2)" in html
    assert "Tertiary — not counted" in html
    assert "Not yet reviewed — not counted" in html
    assert "<details class=\"not-counted-sources\">" in html  # collapsed by default (no 'open')
    assert "Weak / excluded" not in html
    assert "Compromised source" not in html


def test_only_tertiary_sources_shows_no_counted_message():
    html = _render([_src(1, "https://wiki.example/x", "tertiary", indep="neutral")])
    assert "No source counts toward this rating" in html
    assert "No sources were stored for this judgment" not in html
    assert "not counted (1)" in html


def test_no_sources_at_all_keeps_old_message():
    html = _render([])
    assert "No sources were stored for this judgment" in html
    assert "not-counted-sources" not in html
