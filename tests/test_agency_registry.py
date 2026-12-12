"""Registry classification of the wire agencies (Marc 2026-12-12).

Every agency in agencies.AGENCY_HOME_DOMAINS is registered on all its home domains, so that a
reprint takes the agency's own classification (count_sources rule 8, engine._as_agency) and
never falls back to the outlet's classification.
"""
import pytest

import backend.analysis.engine as eng
from backend.analysis.rating import ThresholdCount
from backend.sources.agencies import AGENCY_HOME_DOMAINS
from backend.sources.registries import lookup_source_all_registries


@pytest.fixture(autouse=True)
def _fresh_agency_caches():
    eng.reset_agency_caches()
    yield
    eng.reset_agency_caches()


def _reprint(url, byline, supports=True):
    return {"url": url, "tier": "secondary", "is_independent": True, "relevance_score": 0.9,
            "supports_claim": supports, "title": "", "excerpt": f"City ({byline}) - text"}


@pytest.mark.parametrize("agency,domain",
                         [(a, d) for a, doms in AGENCY_HOME_DOMAINS.items() for d in doms])
def test_every_agency_home_domain_is_registered(agency, domain):
    assert lookup_source_all_registries(f"https://{domain}/") is not None, (agency, domain)


@pytest.mark.parametrize("agency", sorted(AGENCY_HOME_DOMAINS))
def test_agency_entry_is_found(agency):
    assert eng._agency_entry(agency) is not None


@pytest.mark.parametrize("agency,independent", [
    ("AP", True), ("AFP", True), ("Reuters", True), ("dpa", True), ("SDA", True),
    ("APA", True), ("ANSA", True), ("EFE", False), ("TASS", False),
])
def test_agency_classification(agency, independent):
    entry = eng._agency_entry(agency)
    assert eng.independence_bool(entry["is_independent"]) is independent
    assert entry["tier"] == "secondary"


def test_reprint_of_an_independent_agency_counts():
    c = eng.count_sources([_reprint("https://www.zeit.de/a", "dpa")])
    assert c.verifying == ThresholdCount(independent=1)


@pytest.mark.parametrize("byline", ["TASS", "EFE"])
def test_reprint_of_a_not_independent_agency_never_counts(byline):
    c = eng.count_sources([_reprint("https://www.zeit.de/a", byline)])
    assert c.verifying == ThresholdCount()


def test_further_agency_domains_share_one_slot():
    from backend.sources.evaluator import institution_slot
    assert institution_slot("https://ap.org/x") == institution_slot("https://apnews.com/y")
    assert institution_slot("https://dpa.de/x") == institution_slot("https://dpa.com/y")
    assert institution_slot("https://tass.com/x") == institution_slot("https://tass.ru/y")


def test_dw_is_not_independent_and_afp_is_independent():
    # Marc 2026-12-12: §2.4 criterion 2 (>50% state funding) applied consistently.
    from backend.sources.registries import lookup_source_all_registries as lk
    assert eng.independence_bool(lk("https://www.dw.com/de/x")["is_independent"]) is False
    assert eng.independence_bool(lk("https://www.afp.com/x")["is_independent"]) is True
