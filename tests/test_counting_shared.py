"""THE counting rule is one shared function (engine.count_sources) used by both pipelines,
and its result does not depend on the order in which a model listed its sources.

Scenarios S1-S4 are the counter-examples from review 6 (2026-12-01).
Institution conflict (Marc decision 2026-12-01, option C): an institution cited both for
and against the claim counts on neither side.
"""
import itertools
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from backend.analysis import consensus as cons
from backend.analysis import engine as eng
from backend.analysis.rating import EpistemicRating, ThresholdCount


def _s(url, supports=True, indep=True, tier="secondary", excerpt=""):
    return {"url": url, "tier": tier, "is_independent": indep, "relevance_score": 0.9,
            "supports_claim": supports, "title": "", "excerpt": excerpt}


S1 = [_s("https://www.cfr.org/a", True, "neutral"), _s("https://www.cfr.org/b", False, "neutral"),
      _s("https://www.reuters.com/x"), _s("https://apnews.com/y")]
S2 = [_s("https://www.reuters.com/a", True), _s("https://www.reuters.com/b", False),
      _s("https://apnews.com/y"), _s("https://www.bbc.com/z")]
S3 = [_s("https://apnews.com/a", excerpt="Berlin (Reuters) - x"), _s("https://www.spiegel.de/a", excerpt="Berlin (Reuters) - x"),
      _s("https://www.spiegel.de/b"), _s("https://www.bbc.com/z")]
S4 = [_s("https://apnews.com/a", excerpt="Berlin (Reuters) - x"), _s("https://www.bbc.com/z"),
      _s("https://www.cfr.org/a", True, "neutral", excerpt="Berlin (Reuters) - x"), _s("https://www.cfr.org/b", True, "neutral")]
SCENARIOS = {"S1": S1, "S2": S2, "S3": S3, "S4": S4}


def _key(c):
    return (c.verifying, c.debunking, c.verifying_quality, c.debunking_quality,
            c.has_independent_qualifying, tuple(sorted(t.value for t in c.verifying_tiers)),
            tuple(sorted(t.value for t in c.debunking_tiers)), c.conflicted_slots)


def test_both_pipelines_use_the_same_function():
    assert cons.count_sources is eng.count_sources
    src_c = open(cons.__file__, encoding="utf-8").read()
    src_e = open(eng.__file__, encoding="utf-8").read()
    # no second counting loop left in either pipeline (institution-slot dedup only in count_sources)
    assert "seen_domains" not in src_c
    assert src_e.count("own: dict[bool, dict[str, dict]]") == 1   # the one counting loop
    assert "_c = count_sources(sources_data" in src_c and "_c = count_sources(sources_data" in src_e


@pytest.mark.parametrize("name", SCENARIOS)
def test_count_is_order_independent(name):
    results = {_key(eng.count_sources(list(p))) for p in itertools.permutations(SCENARIOS[name])}
    assert len(results) == 1, name


@pytest.mark.parametrize("name", SCENARIOS)
def test_consensus_process_sources_is_order_independent(name):
    with patch.object(cons, "evaluate_source", lambda s: dict(s)):
        results = {(r.verifying, r.debunking, r.verifying_quality, r.debunking_quality, r.derived)
                   for r in (cons._process_sources(list(p)) for p in itertools.permutations(SCENARIOS[name]))}
    assert len(results) == 1, name


def test_s1_conflicting_institution_counts_on_neither_side():
    c = eng.count_sources(S1)
    assert "cfr.org" in c.conflicted_slots
    assert c.verifying == ThresholdCount(independent=2, soft_state=0, neutral=0)
    assert c.debunking == ThresholdCount()


def test_s2_conflict_applies_to_independent_sources_too():
    c = eng.count_sources(S2)
    assert c.verifying.independent == 2 and c.debunking.independent == 0


def test_s3_agency_duplicate_does_not_block_its_institution():
    # apnews + spiegel/a share the Reuters story (one counts); spiegel/b must still count.
    c = eng.count_sources(S3)
    assert c.verifying.independent == 3


def test_s4_independent_keeps_agency_place_neutral_fills_extra_place():
    c = eng.count_sources(S4)
    assert c.verifying == ThresholdCount(independent=2, soft_state=0, neutral=1)


def test_non_counting_source_never_takes_a_neutral_slot():
    # hard (not independent, no soft flag) and neutral in the same slot: the neutral one counts
    srcs = [_s("https://www.cfr.org/hard", True, False), _s("https://www.cfr.org/n", True, "neutral"),
            _s("https://www.reuters.com/a"), _s("https://apnews.com/b")]
    for p in itertools.permutations(srcs):
        assert eng.count_sources(list(p)).verifying.neutral == 1


# ── engine end-to-end (single-model path), same input in different orders ─────

def _run_engine(sources, rating):
    from unittest.mock import MagicMock
    from backend.db.models import Judgment
    from backend.sources import evaluator as ev
    mock_claim = MagicMock(); mock_claim.text = "Test claim"
    mock_session = MagicMock(); mock_session.get.return_value = mock_claim
    captured = {}
    mock_session.add.side_effect = lambda o: captured.__setitem__("j", o) if isinstance(o, Judgment) else None
    mock_session.add_all.side_effect = lambda objs: None
    data = {"rationale": "test", "rating": rating, "sources": sources}
    with patch.object(eng, "_phase1_search", return_value="Source 1: f\nURL: https://example.com/t\nExcerpt: e."), \
         patch.object(eng, "_phase2_judgment", return_value=data), \
         patch.object(eng, "_get_client", return_value=MagicMock()), \
         patch.object(eng, "evaluate_source", lambda s: dict(s)), \
         patch.object(ev, "_track_unregistered_source", lambda *a, **k: None):
        eng.analyze_claim("claim-1", mock_session)
    return captured["j"].rating


@pytest.mark.parametrize("name", ["S3", "S4"])
def test_engine_end_to_end_order_independent_and_equal_to_consensus(name):
    ratings = {_run_engine([dict(x) for x in p], "verified") for p in itertools.permutations(SCENARIOS[name])}
    assert ratings == {EpistemicRating.VERIFIED}, (name, ratings)


def test_locales_have_conflict_reason_and_rule3_sentence():
    root = Path(__file__).resolve().parents[1]
    for p in sorted(root.glob("frontend/locales/*/translation.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        assert d["result"]["reason_institution_conflict"], p
    en = json.loads((root / "frontend/locales/en/translation.json").read_text(encoding="utf-8"))["methodology"]
    assert "Within one model's analysis" in en["rule3"] and "counts on neither side" in en["rule3"]
    assert "institution or news agency" in en["rule3"] and "with the agency's classification" in en["rule3"]
    assert "Reprints in outlets that are not independent do not count" in en["rule3"]
    assert "requirement of at least one independent source" not in en["independence_p3"]


# ── Review 7 (2026-12-01): duplicate URLs, wire reprints, shuffle test, display ─

def test_same_url_twice_is_one_source_in_any_order():
    srcs = [_s("https://apnews.com/x", excerpt="Berlin (Reuters) - x"), _s("https://apnews.com/x"),
            _s("https://www.spiegel.de/y", excerpt="Berlin (Reuters) - x"), _s("https://www.bbc.co.uk/z")]
    results = {_key(eng.count_sources(list(p))) for p in itertools.permutations(srcs)}
    assert len(results) == 1


def test_wire_reprint_does_not_trigger_institution_conflict():
    # Spiegel reprints a Reuters story that supports the claim; Spiegel's own reporting contradicts.
    srcs = [_s("https://apnews.com/a"), _s("https://www.bbc.com/b"),
            _s("https://www.reuters.com/c", excerpt="London (Reuters) - x"),
            _s("https://www.spiegel.de/r", excerpt="London (Reuters) - x"),
            _s("https://www.spiegel.de/own", False), _s("https://www.theguardian.com/g", False),
            _s("https://www.nytimes.com/n", False)]
    c = eng.count_sources(srcs)
    assert "spiegel.de" not in c.conflicted_slots
    assert c.debunking.independent == 3


def test_institution_conflict_still_applies_to_own_reporting():
    srcs = [_s("https://www.spiegel.de/a"), _s("https://www.spiegel.de/b", False)]
    assert "spiegel.de" in eng.count_sources(srcs).conflicted_slots


_POOL = ["https://www.reuters.com/{}", "https://apnews.com/{}", "https://www.bbc.com/{}",
         "https://www.bbc.co.uk/{}", "https://www.spiegel.de/{}", "https://www.cfr.org/{}",
         "https://www.nytimes.com/{}", "https://www.un.org/{}", "http://kremlin.ru/{}",
         "https://ncbi.nlm.nih.gov/{}", "https://pubmed.ncbi.nlm.nih.gov/{}", ""]


def test_random_source_sets_are_order_independent():
    import random
    rng = random.Random(20261201)
    for _ in range(1000):
        n = rng.randint(1, 7)
        srcs = []
        for i in range(n):
            url = rng.choice(_POOL).format(rng.choice(["a", "b", "c"]))
            url = url if "{}" not in url and url != "" else ""
            srcs.append({"url": url, "tier": rng.choice(["primary", "secondary", "tertiary", "bogus"]),
                         "is_independent": rng.choice([True, False, "neutral"]),
                         "relevance_score": rng.choice([0.5, 0.7, 0.9]),
                         "supports_claim": rng.choice([True, False]), "title": "",
                         "excerpt": rng.choice(["", "Paris (AFP) - x", "Berlin (Reuters) - y"]),
                         "political_pressure_documented": rng.choice([None, False, True])})
        ref = _key(eng.count_sources(list(srcs)))
        for _ in range(6):
            sh = list(srcs); rng.shuffle(sh)
            assert _key(eng.count_sources(sh)) == ref, srcs


def test_display_does_not_mark_institution_conflict_variant_a():
    from types import SimpleNamespace
    from backend.api import _split_counted_sources
    rows = [SimpleNamespace(url=u, tier=SimpleNamespace(value="secondary"), relevance_score=0.9,
                            supports_claim=sup, is_independent=True, independence_label="independent")
            for u, sup in [("https://www.cfr.org/a", True), ("https://www.cfr.org/b", False)]]
    counted, rest = _split_counted_sources(rows)
    assert len(counted) == 2 and rest == []
    assert not any(getattr(r, "institution_conflict", False) for r in rows)


def test_consensus_logs_carry_claim_and_model():
    src = open(cons.__file__, encoding="utf-8").read()
    assert src.count('leg=" (Mistral)"') == 2 and src.count('leg=" (Claude)"') == 1


# ── Review 8 (2026-12-01): reprints count for the agency, merge relevance, renaming ──

def test_reprint_never_takes_the_outlets_own_place():
    # Spiegel reprints Reuters (supporting, alphabetically first and the first Reuters copy);
    # Spiegel's own reporting contradicts. The own report must always keep its place.
    srcs = [_s("https://www.spiegel.de/a", excerpt="London (Reuters) - x"),
            _s("https://www.spiegel.de/z", False), _s("https://www.theguardian.com/g", False),
            _s("https://www.nytimes.com/n", False)]
    for p in itertools.permutations(srcs):
        c = eng.count_sources(list(p))
        assert c.debunking.independent == 3 and c.verifying.independent == 1


def test_reprint_and_own_report_on_same_side_count_once_variant_b():
    # Marc 2026-12-01, variant B: an outlet contributes at most one source per side.
    srcs = [_s("https://www.spiegel.de/a", excerpt="London (Reuters) - x"), _s("https://www.spiegel.de/b")]
    assert eng.count_sources(srcs).verifying.independent == 1


def test_reprint_counts_once_per_agency_and_side():
    srcs = [_s("https://www.spiegel.de/a", excerpt="London (Reuters) - x"),
            _s("https://www.zeit.de/a", excerpt="London (Reuters) - x"),
            _s("https://www.reuters.com/a", excerpt="London (Reuters) - x")]
    assert eng.count_sources(srcs).verifying.independent == 1


def test_merge_keeps_a_copy_above_the_relevance_threshold():
    low = dict(_s("https://www.reuters.com/x", tier="primary"), relevance_score=0.5)
    high = dict(_s("https://www.reuters.com/x", tier="secondary"), relevance_score=0.9)
    for p in ([low, high], [high, low]):
        assert eng.count_sources(list(p)).verifying.independent == 1


def test_reprint_rule_only_for_independent_secondary():
    soft = {"url": "https://www.un.org/a", "tier": "primary", "is_independent": False,
            "political_pressure_documented": False, "relevance_score": 0.9,
            "supports_claim": True, "title": "", "excerpt": "Geneva (Reuters) - x"}
    assert eng._reprint_agency(soft) is None
    assert eng._reprint_agency(_s("https://www.spiegel.de/a", excerpt="Berlin (Reuters) - x")) == ("Reuters",)


def test_url_renaming_within_an_institution_does_not_change_the_result():
    import random
    rng = random.Random(81)
    for _ in range(300):
        srcs = []
        for _ in range(rng.randint(1, 6)):
            base = rng.choice([u for u in _POOL if u])
            srcs.append({"url": base.format(rng.choice(["a", "b", "c"])),
                         "tier": rng.choice(["primary", "secondary"]),
                         "is_independent": rng.choice([True, False, "neutral"]),
                         "relevance_score": 0.9, "supports_claim": rng.choice([True, False]),
                         "title": "", "excerpt": rng.choice(["", "Paris (AFP) - x"])})
        # rename only the path (last segment), never the host: same institution, other URL order
        mapping = {"a": "zz-a", "b": "0-b", "c": "c"}
        ren = [dict(x, url=x["url"].rsplit("/", 1)[0] + "/" + mapping[x["url"].rsplit("/", 1)[1]]) for x in srcs]
        assert _key(eng.count_sources(srcs))[:4] == _key(eng.count_sources(ren))[:4], srcs


def test_same_url_both_sides_with_one_agency_copy_is_not_a_conflict_marc_decision():
    # Marc 2026-12-01: contradictions from the same search are not handled in this special
    # case; option C (own reporting on both sides) still applies.
    srcs = [_s("https://www.spiegel.de/x", True, excerpt="Berlin (Reuters) - x"),
            _s("https://www.spiegel.de/x", False)]
    c = eng.count_sources(srcs)
    assert "spiegel.de" not in c.conflicted_slots
    assert c.verifying.independent == 1 and c.debunking.independent == 1


# ── Review 9 (2026-12-01): agency own site, variant B ──────────────────────────

def test_agency_own_site_is_never_a_reprint_and_counts_once():
    srcs = [_s("https://www.reuters.com/a", excerpt="London (Reuters) - x"), _s("https://www.reuters.com/b")]
    assert eng._reprint_agency(srcs[0]) is None
    assert eng.count_sources(srcs).verifying.independent == 1


def test_agency_own_site_on_both_sides_is_an_institution_conflict():
    srcs = [_s("https://www.reuters.com/a", True, excerpt="London (Reuters) - x"),
            _s("https://www.reuters.com/b", False)]
    c = eng.count_sources(srcs)
    assert "reuters.com" in c.conflicted_slots
    assert c.verifying.independent == 0 and c.debunking.independent == 0


def test_agency_own_site_takes_the_agency_place():
    srcs = [_s("https://www.reuters.com/a"), _s("https://www.spiegel.de/r", excerpt="London (Reuters) - x")]
    assert eng.count_sources(srcs).verifying.independent == 1


def test_variant_b_one_outlet_cannot_reach_the_threshold_alone():
    srcs = [_s("https://www.spiegel.de/own"), _s("https://www.spiegel.de/r", excerpt="London (Reuters) - x"),
            _s("https://www.spiegel.de/f", excerpt="Paris (AFP) - y")]
    assert eng.count_sources(srcs).verifying.independent == 1


def test_variant_b_counts_the_most_distinct_origins_independent_of_names():
    # spiegel reprints Reuters and AFP, zeit reprints Reuters: best = spiegel/AFP + zeit/Reuters = 2,
    # whatever the URLs are called.
    for a, f, z in [("a", "b", "c"), ("z", "a", "m"), ("m", "z", "a")]:
        srcs = [_s(f"https://www.spiegel.de/{a}", excerpt="London (Reuters) - x"),
                _s(f"https://www.spiegel.de/{f}", excerpt="Paris (AFP) - y"),
                _s(f"https://www.zeit.de/{z}", excerpt="London (Reuters) - x")]
        for p in itertools.permutations(srcs):
            assert eng.count_sources(list(p)).verifying.independent == 2


def test_variant_b_prefers_independent_reprint_over_neutral():
    srcs = [_s("https://www.zeit.de/a", excerpt="London (Reuters) - x"),
            _s("https://www.cfr.org/a", True, "neutral", excerpt="London (Reuters) - x")]
    c = eng.count_sources(srcs)
    assert c.verifying == ThresholdCount(independent=1, soft_state=0, neutral=0)


def test_agency_home_domains_cover_all_agencies():
    from backend.sources import agencies
    assert set(agencies.AGENCY_HOME_DOMAINS) == set(agencies._AGENCIES)


# ── Review 10 (2026-12-01): rule 1, home domains, option C for agencies, agency class ──

@pytest.fixture
def no_agency_registry():
    # agency classification unknown → reprint keeps the outlet's classification
    with patch.object(eng, "_agency_entry", lambda a: None):
        yield


def test_non_counting_agency_site_does_not_block_a_reprint(no_agency_registry):
    srcs = [_s("https://www.ansa.it/a", tier="tertiary", indep="neutral"),
            _s("https://www.corriere.it/b", excerpt="Roma (ANSA) - x")]
    c = eng.count_sources(srcs)
    assert c.verifying.independent + c.verifying.neutral + c.verifying.soft_state == 1


def test_hard_own_page_does_not_block_a_reprint(no_agency_registry):
    hard = {"url": "https://www.tass.ru/a", "tier": "secondary", "is_independent": False,
            "political_pressure_documented": True, "relevance_score": 0.9,
            "supports_claim": True, "title": "", "excerpt": ""}
    srcs = [hard, _s("https://www.zeit.de/z", excerpt="Moskau (TASS) - x")]
    assert eng.count_sources(srcs).verifying.independent == 1


def test_all_own_domains_of_an_agency_count_once():
    srcs = [_s("https://apnews.com/a"), _s("https://www.ap.org/b")]
    assert eng.count_sources(srcs).verifying.independent == 1


def test_option_c_for_agencies_via_reprints(no_agency_registry):
    srcs = [_s("https://www.spiegel.de/a", True, excerpt="London (Reuters) - x"),
            _s("https://www.zeit.de/b", False, excerpt="London (Reuters) - y")]
    c = eng.count_sources(srcs)
    assert c.verifying.independent == 0 and c.debunking.independent == 0


def test_option_c_for_agencies_own_site_blocks_its_reprints(no_agency_registry):
    srcs = [_s("https://www.reuters.com/a", True), _s("https://www.reuters.com/b", False),
            _s("https://www.spiegel.de/c", True, excerpt="London (Reuters) - x")]
    c = eng.count_sources(srcs)
    assert c.verifying.independent == 0 and c.debunking.independent == 0


def test_reprint_takes_the_agency_classification():
    hard_entry = {"is_independent": False, "political_pressure_documented": True, "tier": "secondary"}
    with patch.object(eng, "_agency_entry", lambda a: hard_entry if a == "TASS" else None):
        srcs = [_s("https://www.zeit.de/z", excerpt="Moskau (TASS) - x")]
        assert eng.count_sources(srcs).verifying == ThresholdCount()


def test_best_reprint_set_prefers_independent_over_more_sources(no_agency_registry):
    # Outlet O has an independent page (Reuters) and a neutral page (AFP); outlet N (neutral)
    # reprints Reuters. "Most sources" would take O/AFP + N/Reuters (0 independent);
    # independence first takes O/Reuters (1 independent).
    srcs = [_s("https://o.example/1", excerpt="London (Reuters) - x"),
            _s("https://o.example/2", True, "neutral", excerpt="Paris (AFP) - y"),
            _s("https://n.example/1", True, "neutral", excerpt="London (Reuters) - x")]
    assert eng.count_sources(srcs).verifying.independent == 1


def test_soft_state_and_neutral_in_one_institution_do_not_depend_on_names():
    for a, b in [("a", "b"), ("b", "a")]:
        soft = {"url": f"https://www.cfr.org/{a}", "tier": "secondary", "is_independent": False,
                "political_pressure_documented": False, "relevance_score": 0.9,
                "supports_claim": True, "title": "", "excerpt": ""}
        neutral = _s(f"https://www.cfr.org/{b}", True, "neutral")
        c = eng.count_sources([soft, neutral, _s("https://www.reuters.com/x"), _s("https://www.bbc.com/y")])
        assert c.verifying == ThresholdCount(independent=2, soft_state=1, neutral=0)


# ── Review 11 (2026-12-01): agency tertiary pre-step; soft-state reprints; no hard-state reprints ──

def test_tertiary_agency_page_ignored_when_agency_has_a_countable_reprint(no_agency_registry):
    srcs = [_s("https://www.ansa.it/a", False, tier="tertiary"),
            _s("https://www.corriere.it/b", excerpt="Roma (ANSA) - x")]
    c = eng.count_sources(srcs)
    assert c.verifying.independent == 1 and c.debunking == ThresholdCount()


def test_soft_state_outlet_reprint_counts_for_the_agency():
    soft = {"url": "https://www.rsi.ch/a", "tier": "secondary", "is_independent": False,
            "political_pressure_documented": False, "relevance_score": 0.9,
            "supports_claim": True, "title": "", "excerpt": "Lugano (Reuters) - x"}
    assert eng._reprint_agency(soft) == ("Reuters",)
    with patch.object(eng, "_agency_entry", lambda a: {"is_independent": True}):
        c = eng.count_sources([soft])
    assert c.verifying == ThresholdCount(independent=1)


def test_hard_state_outlet_page_is_never_a_reprint(no_agency_registry):
    hard = {"url": "https://www.rt.com/a", "tier": "secondary", "is_independent": False,
            "political_pressure_documented": True, "relevance_score": 0.9,
            "supports_claim": True, "title": "", "excerpt": "Moscow (Reuters) - x"}
    assert eng._reprint_agency(hard) is None
    c = eng.count_sources([hard, _s("https://www.spiegel.de/b", excerpt="London (Reuters) - x")])
    assert c.verifying == ThresholdCount(independent=1)


# ── Review 11b (2026-12-01): guard, merge, conflicted_slots, real rule 8 path, caches ──

@pytest.fixture(autouse=True)
def _fresh_agency_caches():
    eng.reset_agency_caches()
    yield
    eng.reset_agency_caches()


def test_callers_stay_within_the_exhaustive_limit():
    assert eng.MAX_SOURCES <= eng.MAX_REPRINTS_EXHAUSTIVE


def test_too_many_reprints_is_a_hard_error():
    avail = [({"url": f"https://o{i}.example/"}, "Reuters", f"o{i}", {"tier": "secondary", "is_independent": True})
             for i in range(eng.MAX_REPRINTS_EXHAUSTIVE + 1)]
    with pytest.raises(ValueError):
        eng._best_reprint_set(avail)


def test_merge_keeps_the_copy_that_can_count():
    soft_tertiary = {"url": "https://www.cfr.org/a", "tier": "tertiary", "is_independent": False,
                     "political_pressure_documented": False, "relevance_score": 0.9,
                     "supports_claim": True, "title": "", "excerpt": ""}
    neutral_primary = _s("https://www.cfr.org/a", True, "neutral", tier="primary")
    for order in ([soft_tertiary, neutral_primary], [neutral_primary, soft_tertiary]):
        merged = eng._merge_duplicate_urls(order)
        assert len(merged) == 1 and merged[0]["tier"] == "primary"


def test_agency_conflict_via_reprints_is_in_conflicted_slots(no_agency_registry):
    srcs = [_s("https://www.spiegel.de/a", True, excerpt="London (Reuters) - x"),
            _s("https://www.zeit.de/b", False, excerpt="London (Reuters) - y")]
    assert "agency:Reuters" in eng.count_sources(srcs).conflicted_slots


def test_rule_8_real_registry_path():
    # No patch: the agency classification comes from the real registry entry.
    from backend.sources.registries import lookup_source_all_registries
    entry = eng._agency_entry("Reuters")
    assert entry is not None and entry is lookup_source_all_registries("https://reuters.com/")
    src = _s("https://www.example-outlet.org/a", True, "neutral", excerpt="London (Reuters) - x")
    counted = eng._as_agency(src, "Reuters")
    assert counted["is_independent"] == entry["is_independent"]
