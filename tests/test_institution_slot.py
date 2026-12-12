"""institution_slot(): one dedup/grouping slot per institution (Marc decision 2026-11-30, option C).

- Separately registered institutions under an umbrella domain count separately
  (ecb.europa.eu / curia.europa.eu, bfs.admin.ch / seco.admin.ch).
- Unregistered subdomains fall back to the umbrella (www.admin.ch → admin.ch).
- `same_institution_as` merges domains of ONE institution (portal.ksh.hu → ksh.hu,
  bbc.co.uk → bbc.com), also across registrable domains.
- Public-suffix splits from the TLD fix are never undone by broad portal entries
  (cabinetoffice.gov.uk stays its own slot although gov.uk is registered).
Symmetric for all countries; identical in engine.py and consensus.py.
"""
import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from backend.analysis.rating import EpistemicRating, SourceTier, ThresholdCount, threshold_met
from backend.sources.evaluator import extract_domain, institution_slot

_REGISTRY = Path(__file__).resolve().parents[1] / "backend/sources/registries/registry.json"
P, T = SourceTier.PRIMARY, SourceTier.TERTIARY


@pytest.mark.parametrize("url,expected", [
    # registered institutions under an umbrella → own slot
    ("https://www.ecb.europa.eu/press", "ecb.europa.eu"),
    ("https://curia.europa.eu/juris", "curia.europa.eu"),
    ("https://www.europarl.europa.eu/news", "europarl.europa.eu"),
    ("https://www.bfs.admin.ch/bfs/de", "bfs.admin.ch"),
    ("https://www.seco.admin.ch/x", "seco.admin.ch"),
    ("https://echr.coe.int/x", "echr.coe.int"),
    ("https://rosstat.gov.ru/x", "rosstat.gov.ru"),
    ("https://duma.gov.ru/x", "duma.gov.ru"),
    # unregistered subdomains → umbrella / most specific registered parent
    ("https://www.admin.ch/gov/de", "admin.ch"),
    ("https://www.fedlex.admin.ch/eli", "admin.ch"),
    ("https://european-union.europa.eu/x", "europa.eu"),
    ("https://commission.ec.europa.eu/x", "ec.europa.eu"),
    ("https://example.gov.ru/x", "gov.ru"),
    # same_institution_as → canonical slot
    ("https://eurostat.ec.europa.eu/x", "ec.europa.eu"),
    ("https://portal.ksh.hu/x", "ksh.hu"),
    ("https://stats.oecd.org/x", "oecd.org"),
    ("https://press.un.org/en", "un.org"),
    ("https://openknowledge.worldbank.org/x", "worldbank.org"),
    ("https://www.lemo.dhm.de/x", "dhm.de"),
    ("https://pubmed.ncbi.nlm.nih.gov/123", "ncbi.nlm.nih.gov"),
    ("https://www.bundesgericht.ch/x", "bger.ch"),
    ("https://www.turkstat.gov.tr/x", "tuik.gov.tr"),
    ("https://ukrstat.gov.ua/x", "stat.gov.ua"),
    ("https://www.bbc.co.uk/news", "bbc.com"),
    ("https://iea.blob.core.windows.net/assets/x.pdf", "iea.org"),
    ("https://www.the-independent.com/x", "independent.co.uk"),
    ("https://www.msnbc.com/x", "ms.now"),
    ("https://unric.org/de/x", "un.org"),
    ("https://www.hanisauland.de/x", "bpb.de"),
    ("https://www.amnesty-todesstrafe.de/x", "amnesty.de"),
    ("https://euvsdisinfo.eu/x", "eeas.europa.eu"),
    ("https://www.nordicstatistics.org/x", "norden.org"),
    # public-suffix split is not undone by a broader portal entry
    ("https://www.ons.gov.uk/x", "ons.gov.uk"),
    ("https://www.cabinetoffice.gov.uk/x", "cabinetoffice.gov.uk"),
    ("https://www.economie.gouv.fr/x", "economie.gouv.fr"),
    ("https://www.stat.go.jp/x", "stat.go.jp"),
    # registered wildcard-style entries and unregistered domains unchanged
    ("https://de.wikipedia.org/wiki/X", "wikipedia.org"),
    ("https://www.reuters.com/a", "reuters.com"),
    ("https://unregistered-example.org/a", "unregistered-example.org"),
])
def test_institution_slot(url, expected):
    assert institution_slot(url) == expected


@pytest.mark.parametrize("url", ["", "not a url", "http://{/path", "https://localhost/x"])
def test_none_exactly_when_extract_domain_none(url):
    assert (institution_slot(url) is None) == (extract_domain(url) is None)


def test_same_institution_as_targets_are_valid():
    sources = json.loads(_REGISTRY.read_text(encoding="utf-8"))["sources"]
    by_dom = {e["domain"]: e for e in sources}
    aliased = [e for e in sources if "same_institution_as" in e]
    assert len(aliased) == 25   # 2026-12-12: +dpa.de, tass.com, ap.org; +xinhua.net, ukrinform.net, anadoluajansi.com.tr
    for e in aliased:
        target = e["same_institution_as"]
        assert target != e["domain"], e["domain"]
        assert target in by_dom, f"{e['domain']} → {target} is not a registry entry"
        assert "same_institution_as" not in by_dom[target], f"chained alias at {target}"


def test_alias_and_target_share_a_slot_for_every_alias():
    sources = json.loads(_REGISTRY.read_text(encoding="utf-8"))["sources"]
    for e in sources:
        if "same_institution_as" in e:
            assert institution_slot(f"https://{e['domain']}/") == \
                   institution_slot(f"https://{e['same_institution_as']}/"), e["domain"]


def test_every_registry_entry_without_alias_is_its_own_slot():
    """Option C invariant: a registered institution never loses its slot to another entry."""
    sources = json.loads(_REGISTRY.read_text(encoding="utf-8"))["sources"]
    slots = {}
    for e in sources:
        if "same_institution_as" in e:
            continue
        slot = institution_slot(f"https://{e['domain']}/")
        assert slot not in slots, f"{e['domain']} and {slots.get(slot)} share slot {slot}"
        slots[slot] = e["domain"]


# ── pipelines ─────────────────────────────────────────────────────────────────

def _src(url, tier="primary", indep=True):
    return {"url": url, "title": "t", "excerpt": "", "tier": tier,
            "is_independent": indep, "relevance_score": 0.9, "supports_claim": True}


_EU_THREE = [_src("https://www.ecb.europa.eu/a"), _src("https://curia.europa.eu/b"),
             _src("https://www.europarl.europa.eu/c")]


def _process(sources):
    from backend.analysis import consensus as cons
    with patch("backend.analysis.consensus.evaluate_source", side_effect=lambda s: s):
        return cons._process_sources(sources)


def test_consensus_three_eu_institutions_count_three_times():
    """Three registered EU institutions get three slots (evaluate_source is mocked here, so
    the test dicts' independence is used as given; the soft/hard registry rule is covered in
    tests/test_independent_threshold.py with the real registry)."""
    res = _process(_EU_THREE)
    assert res.verifying == ThresholdCount(independent=3)
    assert threshold_met(res.verifying) is True


def test_consensus_same_institution_counts_once():
    res = _process([_src("https://www.bbc.com/a", "secondary"),
                    _src("https://www.bbc.co.uk/b", "secondary")])
    assert len(res.verifying_tiers) == 1 and res.verifying.independent == 1


def test_consensus_tertiary_pubmed_skipped_when_ncbi_secondary_present():
    tiers = _process([_src("https://pubmed.ncbi.nlm.nih.gov/1", "tertiary"),
                      _src("https://www.ncbi.nlm.nih.gov/pmc/2", "secondary")]).verifying_tiers
    assert T not in tiers and len(tiers) == 1


def _run_engine(sources):
    """Same pattern as tests/test_tertiary_not_counted.py::_run_engine."""
    from backend.analysis import engine as eng
    from backend.db.models import Judgment

    mock_claim = MagicMock(); mock_claim.text = "Test claim"
    mock_session = MagicMock(); mock_session.get.return_value = mock_claim
    captured: dict = {}
    mock_session.add.side_effect = lambda o: captured.__setitem__("j", o) if isinstance(o, Judgment) else None
    mock_session.add_all.side_effect = lambda objs: None
    data = {"rationale": "test", "rating": "verified", "sources": sources}
    with patch.object(eng, "_phase1_search", return_value="Source 1: f\nURL: https://example.com/t\nExcerpt: e."), \
         patch.object(eng, "_phase2_judgment", return_value=data), \
         patch.object(eng, "_get_client", return_value=MagicMock()), \
         patch("backend.analysis.engine.evaluate_source", side_effect=lambda s: s):
        eng.analyze_claim("claim-1", mock_session)
    return captured["j"]


def test_engine_three_eu_institutions_reach_verified():
    assert _run_engine(_EU_THREE).rating == EpistemicRating.VERIFIED


def test_engine_same_institution_does_not_fill_threshold():
    sources = [_src("https://www.bbc.com/a", "secondary"), _src("https://www.bbc.co.uk/b", "secondary"),
               _src("https://www.reuters.com/c", "secondary")]
    assert _run_engine(sources).rating != EpistemicRating.VERIFIED


def test_strong_domains_use_institution_slot():
    from backend.analysis.engine import _strong_source_domains
    doms = _strong_source_domains([_src("https://www.ecb.europa.eu/a"), _src("https://www.bbc.co.uk/b", "secondary")])
    assert doms == {"ecb.europa.eu", "bbc.com"}


def test_ui_grouping_uses_institution_slot():
    from backend.api import _group_sources_by_domain
    srcs = [MagicMock(url="https://www.bbc.com/a"), MagicMock(url="https://www.bbc.co.uk/b"),
            MagicMock(url="https://www.ecb.europa.eu/c"), MagicMock(url="https://curia.europa.eu/d")]
    groups = _group_sources_by_domain(srcs)
    assert [g["domain"] for g in groups] == ["bbc.com", "ecb.europa.eu", "curia.europa.eu"]
