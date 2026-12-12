"""Persisted count per source (Marc 2026-12-12): SourceCount.status, source_count_fields,
the EvaluatedSource columns and their migrations."""
import random
from pathlib import Path
from unittest.mock import patch

import pytest

import backend.analysis.engine as eng
from backend.analysis.rating import counted_sources


@pytest.fixture(autouse=True)
def _fresh_agency_caches():
    eng.reset_agency_caches()
    yield
    eng.reset_agency_caches()


def _s(url, supports=True, indep=True, tier="secondary", excerpt="", rel=0.9, **kw):
    d = {"url": url, "tier": tier, "is_independent": indep, "relevance_score": rel,
         "supports_claim": supports, "title": "", "excerpt": excerpt}
    d.update(kw)
    return d


def _st(c, url, side=True):
    return c.status[(url, side)]


def test_status_codes():
    soft1 = _s("https://www.admin.ch/a", indep=False, political_pressure_documented=False, tier="primary")
    soft2 = _s("https://www.europa.eu/b", indep=False, political_pressure_documented=False, tier="primary")
    srcs = [_s("https://www.reuters.com/1"), _s("https://www.bbc.com/2"),
            _s("https://www.nytimes.com/3", rel=0.3),
            _s("https://www.zeit.de/4", excerpt="Moskau (TASS) - x"),
            _s("https://www.wikipedia.org/5", tier="tertiary", indep="neutral"),
            _s("https://www.rt.com/6", indep=False), soft1, soft2]
    c = eng.count_sources(srcs)
    assert _st(c, "https://www.reuters.com/1") == ("counted", None)
    assert _st(c, "https://www.bbc.com/2") == ("counted", None)
    assert _st(c, "https://www.nytimes.com/3") == ("low_relevance", "0.30")
    assert _st(c, "https://www.zeit.de/4") == ("agency_not_countable", "TASS")
    assert _st(c, "https://www.wikipedia.org/5")[0] == "tertiary"
    assert _st(c, "https://www.rt.com/6")[0] == "not_independent"
    softs = sorted([_st(c, soft1["url"])[0], _st(c, soft2["url"])[0]])
    assert softs == ["counted", "extra_place_taken"]


def test_extra_place_needs_two_independent():
    soft = _s("https://www.admin.ch/a", indep=False, political_pressure_documented=False, tier="primary")
    c = eng.count_sources([_s("https://www.reuters.com/1"), soft])
    assert _st(c, soft["url"]) == ("extra_needs_two_independent", None)


def test_conflict_and_duplicate_codes():
    c = eng.count_sources([_s("https://www.cfr.org/a", True, "neutral"), _s("https://www.cfr.org/b", False, "neutral")])
    assert _st(c, "https://www.cfr.org/a")[0] == "institution_conflict"
    c = eng.count_sources([_s("https://www.bbc.com/a"), _s("https://www.bbc.com/b")])
    codes = sorted([_st(c, "https://www.bbc.com/a")[0], _st(c, "https://www.bbc.com/b")[0]])
    assert codes == ["already_counted", "counted"]


def test_status_matches_the_threshold_count_on_random_sets():
    rng = random.Random(12)
    doms = ["reuters.com", "bbc.com", "nytimes.com", "zeit.de", "spiegel.de", "admin.ch", "cfr.org", "rt.com"]
    for _ in range(400):
        srcs = []
        for i in range(rng.randint(0, 8)):
            d = rng.choice(doms)
            indep = rng.choice([True, True, "neutral", False])
            extra = {"political_pressure_documented": rng.choice([True, False])} if indep is False else {}
            exc = rng.choice(["", "", "Berlin (dpa) - x", "Moskau (TASS) - x", "(EFE/AFP) x"])
            srcs.append(_s(f"https://www.{d}/{i}", rng.random() < 0.6, indep,
                           rng.choice(["primary", "secondary", "secondary", "tertiary"]), exc,
                           rng.choice([0.9, 0.7, 0.4]), **extra))
        c = eng.count_sources(srcs)
        for side, tc in ((True, c.verifying), (False, c.debunking)):
            n = sum(1 for (u, s), v in c.status.items() if s is side and v[0] == "counted")
            assert n == counted_sources(tc), (srcs, c.status)


def test_source_count_fields_two_legs_and_duplicates():
    st_c = {("https://a.example/1", True): ("counted", None), ("https://b.example/2", True): ("low_relevance", "0.40")}
    st_m = {("https://a.example/1", True): ("already_counted", "a.example"), ("https://c.example/3", False): ("counted", None)}
    seen: set = set()
    f = eng.source_count_fields
    assert f(_s("https://a.example/1"), {"claude": st_c, "mistral": st_m}, seen) == \
        {"cited_by": "claude,mistral", "counted_for": "claude", "count_reason": None}
    assert f(_s("https://b.example/2"), {"claude": st_c, "mistral": st_m}, seen) == \
        {"cited_by": "claude", "counted_for": None, "count_reason": "low_relevance|0.40"}
    assert f(_s("https://c.example/3", False), {"claude": st_c, "mistral": st_m}, seen)["counted_for"] == "mistral"
    assert f(_s("https://a.example/1"), {"claude": st_c, "mistral": st_m}, seen)["count_reason"] == "duplicate_url"
    assert f(_s("https://x.example/9"), {"claude": None}, set()) == \
        {"cited_by": None, "counted_for": None, "count_reason": None}


def test_columns_exist_in_model_startup_and_alembic():
    from backend.db.models import EvaluatedSource
    from backend import api
    cols = {c.name for c in EvaluatedSource.__table__.columns}
    assert {"cited_by", "counted_for", "count_reason"} <= cols
    assert {"cited_by", "counted_for", "count_reason", "in_registry"} <= {n for n, _ in api._EVALUATED_SOURCE_ADDCOLS}
    mig = (Path(__file__).resolve().parents[1] / "alembic/versions/0004_add_count_columns.py").read_text()
    assert 'down_revision = "0003_add_sensitivity_columns"' in mig
