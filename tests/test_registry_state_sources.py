"""Registry: soft/hard state sources (REGISTRY_GOVERNANCE §3.6, Marc decisions 2026-11-30)."""
import json
from pathlib import Path

import pytest

_REG = Path(__file__).resolve().parents[1] / "backend/sources/registries/registry.json"
_SRC = json.loads(_REG.read_text(encoding="utf-8"))["sources"]
_BY = {e["domain"]: e for e in _SRC}
FIELD = "political_pressure_documented"
STATE_TYPES = {"government", "parliament", "election_authority", "central_bank", "court", "audit_office", "statistics_agency"}


def test_every_parliament_is_not_independent_state_source():
    parls = [e for e in _SRC if e.get("institution_type") == "parliament"]
    assert len(parls) >= 37
    for e in parls:
        assert e["is_independent"] is False, e["domain"]
        assert isinstance(e.get(FIELD), bool), e["domain"]
        assert e.get("affiliation_note"), e["domain"]


def test_every_not_independent_state_entry_has_the_field():
    missing = [e["domain"] for e in _SRC
               if e.get("is_independent") is False
               and (e.get("institution_type") in STATE_TYPES
                    or (e.get("institution_type") is None and e["tier"] == "primary"))
               and not isinstance(e.get(FIELD), bool)]
    assert missing == []


def test_field_only_on_not_independent_entries():
    bad = [e["domain"] for e in _SRC if FIELD in e and e.get("is_independent") is not False]
    assert bad == []


@pytest.mark.parametrize("domain", ["duma.gov.ru", "kremlin.ru", "npc.gov.cn", "tbmm.gov.tr", "knesset.gov.il",
                                    "rada.gov.ua", "gov.sa", "uae.gov.ae", "trybunal.gov.pl", "cia.gov",
                                    "verfassungsschutz.de", "stratcomcoe.org", "fbi.gov", "justice.gov",
                                    "vaticanstate.va"])
def test_hard(domain):
    assert _BY[domain][FIELD] is True


@pytest.mark.parametrize("domain", ["bundestag.de", "parlament.ch", "europarl.europa.eu", "house.gov", "admin.ch",
                                    "seco.admin.ch", "bundesregierung.de", "un.org", "bka.de",
                                    "kormany.hu", "ksh.hu", "portal.ksh.hu", "mnb.hu", "parlament.hu"])
def test_soft(domain):
    assert _BY[domain][FIELD] is False


def test_conflict_parties_symmetric():
    """Israel and Ukraine (and Russia) state entries are hard — identical rule for every party."""
    for cc in ("IL", "UA", "RU"):
        ents = [e for e in _SRC if (e.get("country") or "").upper() == cc and FIELD in e]
        assert ents and all(e[FIELD] is True for e in ents), cc


@pytest.mark.parametrize("domain", ["myswitzerland.com", "houseofswitzerland.org", "wko.at", "csr-in-deutschland.de"])
def test_promotional_bodies_are_not_state_sources(domain):
    e = _BY[domain]
    assert e["is_independent"] is False and FIELD not in e and e["institution_type"] == "other"


def test_same_institution_pairs_share_soft_hard():
    for e in _SRC:
        t = e.get("same_institution_as")
        if t and FIELD in e and FIELD in _BY[t]:
            assert e[FIELD] == _BY[t][FIELD], (e["domain"], t)


def test_every_state_entry_in_the_compromised_registry_is_hard():
    """Rule (Marc 2026-11-30): documented political pressure in the compromised-institution
    registry ⇒ hard. Prevents the registry and independence_registry from disagreeing again."""
    from backend.sources.independence_registry import lookup
    offenders = [e["domain"] for e in _SRC if FIELD in e and lookup("https://" + e["domain"] + "/") and e[FIELD] is not True]
    assert offenders == []


def test_compromised_registry_matches_hosts_not_substrings():
    """breitbart.com contains 'rt.com' but is not RT (bug fixed 2026-11-30)."""
    from backend.sources.independence_registry import lookup
    assert lookup("https://www.breitbart.com/politics/x") is None
    assert lookup("https://www.rt.com/news/x") is not None
    assert lookup("https://de.rt.com/x") is not None
    assert lookup("https://www.stats.gov.cn/x") is not None
    assert lookup("https://heart.com/") is None
