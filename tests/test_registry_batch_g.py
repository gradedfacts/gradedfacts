"""Registry Batch G (2026-11-30): new entries, one reclassification, one blacklist."""
from backend.sources.evaluator import evaluate_source, is_documented_disinformation_url
from backend.sources.registries import lookup_source_all_registries


def _cls(url):
    e = lookup_source_all_registries(url)
    return (e["tier"], e["is_independent"]) if e else None


def test_new_entries_classification():
    assert _cls("https://vorarlberg.at/-/x") == ("primary", False)
    assert _cls("https://hlz.hessen.de/x") == ("secondary", True)
    assert _cls("https://www.rnz.co.nz/news/x") == ("secondary", True)
    assert _cls("https://www.vaterland.li/x") == ("secondary", False)
    assert _cls("https://www.news18.com/x") == ("secondary", False)
    assert _cls("https://www.the-independent.com/news/x") == ("secondary", True)


def test_geschichtewiki_reclassified_tertiary_neutral():
    assert _cls("https://www.geschichtewiki.wien.gv.at/Seite") == ("tertiary", "neutral")


def test_ani_blacklisted():
    assert is_documented_disinformation_url("https://www.aninews.in/news/x") is True
    assert evaluate_source({"url": "https://www.aninews.in/news/x", "tier": "secondary",
                            "is_independent": True, "relevance_score": 0.9}) is None


def test_disinformation_blacklist_does_not_hit_other_indian_media():
    assert is_documented_disinformation_url("https://www.news18.com/x") is False
