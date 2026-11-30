"""Result page shows exactly the sources THE RULE counts (api._split_counted_sources, 2026-11-30)."""
import json
from pathlib import Path
from types import SimpleNamespace

from backend.analysis.rating import SourceTier
from backend.api import _split_counted_sources


def _s(url, tier="secondary", indep=True, sup=True, rel=0.9):
    return SimpleNamespace(url=url, tier=SourceTier(tier), is_independent=indep, supports_claim=sup,
                           relevance_score=rel)


def _urls(lst):
    return [s.url for s in lst]


def test_soft_state_source_shown_as_counted_with_two_independent():
    srcs = [_s("https://www.reuters.com/a"), _s("https://apnews.com/b"),
            _s("https://www.un.org/c", "primary", indep=False)]
    counted, rest = _split_counted_sources(srcs)
    assert _urls(counted) == _urls(srcs) and rest == []


def test_soft_state_source_not_counted_without_two_independent():
    srcs = [_s("https://www.bfs.admin.ch/a", "primary"), _s("https://www.seco.admin.ch/b", "primary", indep=False)]
    counted, rest = _split_counted_sources(srcs)
    assert _urls(counted) == ["https://www.bfs.admin.ch/a"]
    assert _urls(rest) == ["https://www.seco.admin.ch/b"]


def test_only_one_soft_state_source_per_side():
    srcs = [_s("https://www.reuters.com/a"), _s("https://apnews.com/b"),
            _s("https://www.un.org/c", "primary", indep=False), _s("https://www.admin.ch/d", "primary", indep=False)]
    counted, rest = _split_counted_sources(srcs)
    assert "https://www.un.org/c" in _urls(counted) and _urls(rest) == ["https://www.admin.ch/d"]


def test_hard_state_and_non_state_not_independent_never_counted():
    srcs = [_s("https://www.reuters.com/a"), _s("https://apnews.com/b"),
            _s("http://kremlin.ru/c", "primary", indep=False), _s("https://www.foxnews.com/d", indep=False)]
    counted, rest = _split_counted_sources(srcs)
    assert _urls(rest) == ["http://kremlin.ru/c", "https://www.foxnews.com/d"]


def test_sides_are_counted_separately():
    # two independent SUPPORTING sources do not unlock a soft state source on the CONTRADICTING side
    srcs = [_s("https://www.reuters.com/a"), _s("https://apnews.com/b"),
            _s("https://www.un.org/c", "primary", indep=False, sup=False)]
    counted, rest = _split_counted_sources(srcs)
    assert _urls(rest) == ["https://www.un.org/c"]


def test_tertiary_and_low_relevance_not_counted_and_order_preserved():
    srcs = [_s("https://en.wikipedia.org/wiki/X", "tertiary"), _s("https://www.reuters.com/a"),
            _s("https://apnews.com/b", rel=0.4)]
    counted, rest = _split_counted_sources(srcs)
    assert _urls(counted) == ["https://www.reuters.com/a"]
    assert _urls(rest) == ["https://en.wikipedia.org/wiki/X", "https://apnews.com/b"]


def test_all_locales_have_the_new_keys():
    for p in sorted(Path(__file__).resolve().parents[1].glob("frontend/locales/*/translation.json")):
        r = json.loads(p.read_text(encoding="utf-8"))["result"]
        assert r.get("reason_not_independent"), p
        assert r["reason_not_independent"].startswith(r["not_independent"]), p
        assert r.get("not_counted_note"), p
