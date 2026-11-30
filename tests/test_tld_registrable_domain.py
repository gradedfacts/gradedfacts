"""extract_domain() must split institutions under multi-part public suffixes.

Before the fix, unrelated institutions under go.jp, gov.uk, ac.uk, gov.ua …
collapsed into ONE domain slot (e.g. stat.go.jp and courts.go.jp → "go.jp"),
so domain dedup silently dropped real primary sources and the UI grouped them
under a bare suffix. Ordinary registrable domains owned by a single government
(admin.ch, europa.eu, gov.ro …) are NOT public suffixes and keep one slot.
"""
import json
import re
from pathlib import Path
from unittest.mock import patch

import pytest

from backend.analysis.rating import SourceTier
from backend.sources.evaluator import _MULTI_PART_TLDS, extract_domain

_REGISTRY = Path(__file__).resolve().parents[1] / "backend/sources/registries/registry.json"

# Registrable domains of ONE government — not on the Public Suffix List.
# All their subdomains intentionally share one slot (same rule as admin.ch).
_NON_PSL_GOVERNMENT_DOMAINS = frozenset({"gov.ro", "gov.ru", "fgov.be", "lrv.lt", "public.lu"})

# Shape of a likely ccTLD second-level suffix. Used only as a guard to force a
# conscious decision (add to _MULTI_PART_TLDS after a PSL check, or to
# _NON_PSL_GOVERNMENT_DOMAINS) when a new registry entry uses such a suffix.
_SUFFIX_SHAPE = re.compile(
    r"^(ac|co|com|edu|gc|go|gob|gouv|gov|govt|gv|ltd|muni|ne|net|nhs|nic|or|org|plc|police|re)\.[a-z]{2}$"
)


@pytest.mark.parametrize("url,expected", [
    ("https://www.stat.go.jp/data", "stat.go.jp"),
    ("https://www.courts.go.jp/app", "courts.go.jp"),
    ("https://www.ons.gov.uk/x", "ons.gov.uk"),
    ("https://www.nationalarchives.gov.uk/x", "nationalarchives.gov.uk"),
    ("https://www.cam.ac.uk/x", "cam.ac.uk"),
    ("https://www150.statcan.gc.ca/x", "statcan.gc.ca"),
    ("https://www.rada.gov.ua/x", "rada.gov.ua"),
    ("https://www.nhk.or.jp/x", "nhk.or.jp"),
    ("https://www.ibge.gov.br/x", "ibge.gov.br"),
    ("https://www.abs.gov.au/x", "abs.gov.au"),
    ("https://www.ine.gob.es/x", "ine.gob.es"),
    ("https://stats.govt.nz/x", "stats.govt.nz"),
    # bare suffix / portal entries stay as they are
    ("https://www.gov.uk/x", "www.gov.uk"),
    ("https://gov.uk/x", "gov.uk"),
    ("https://go.jp/", "go.jp"),
    # pre-existing behaviour unchanged
    ("https://ris.bka.gv.at/doc", "bka.gv.at"),
    ("https://www.bbc.co.uk/news", "bbc.co.uk"),
    ("https://www.reuters.com/a", "reuters.com"),
    # single-government registrable domains keep ONE slot (not public suffixes)
    ("https://www.bfs.admin.ch/x", "admin.ch"),
    ("https://curia.europa.eu/x", "europa.eu"),
    ("https://rosstat.gov.ru/x", "gov.ru"),
    ("https://uefiscdi.gov.ro/x", "gov.ro"),
    ("https://statbel.fgov.be/x", "fgov.be"),
])
def test_extract_domain(url, expected):
    assert extract_domain(url) == expected


def test_former_collisions_are_split():
    pairs = [("stat.go.jp", "courts.go.jp"), ("ons.gov.uk", "nationalarchives.gov.uk"),
             ("cam.ac.uk", "ox.ac.uk"), ("rada.gov.ua", "bank.gov.ua"),
             ("stat.gov.pl", "nik.gov.pl"), ("assembly.go.kr", "nec.go.kr")]
    for a, b in pairs:
        assert extract_domain(f"https://{a}/") != extract_domain(f"https://{b}/"), (a, b)


def test_suffix_list_is_well_formed():
    for suf in _MULTI_PART_TLDS:
        assert suf == suf.lower() and suf.count(".") == 1, suf
    assert not (_MULTI_PART_TLDS & _NON_PSL_GOVERNMENT_DOMAINS)


def test_no_registry_entry_collapses_to_a_bare_suffix():
    """Guard for future registry additions (e.g. a new *.gov.sg entry)."""
    sources = json.loads(_REGISTRY.read_text(encoding="utf-8"))["sources"]
    offenders = []
    for e in sources:
        d = e["domain"].lower()
        slot = extract_domain(f"https://{d}/")
        if slot == d:  # entry is itself the portal / registrable domain
            continue
        if _SUFFIX_SHAPE.match(slot) and slot not in _NON_PSL_GOVERNMENT_DOMAINS:
            offenders.append((d, slot))
    assert offenders == [], (
        "Registry entries collapse to a suffix-shaped slot. Check the Public Suffix "
        "List: add the suffix to _MULTI_PART_TLDS, or (if it is one government's "
        f"own domain) to _NON_PSL_GOVERNMENT_DOMAINS: {offenders}"
    )


# ── pipeline effect: two independent primaries under go.jp both count ────────

def _src(url, tier="primary"):
    return {"url": url, "title": "t", "excerpt": "", "tier": tier,
            "is_independent": True, "relevance_score": 0.9, "supports_claim": True}


def test_consensus_counts_both_go_jp_primaries():
    from backend.analysis import consensus as cons
    sources = [_src("https://www.stat.go.jp/a"), _src("https://www.ndl.go.jp/b")]
    with patch("backend.analysis.consensus.evaluate_source", side_effect=lambda s: s):
        tiers = cons._process_sources(sources).verifying_tiers
    assert tiers.count(SourceTier.PRIMARY) == 2


def test_strong_domains_distinguish_go_jp_institutions():
    from backend.analysis.engine import _strong_source_domains
    doms = _strong_source_domains([_src("https://www.stat.go.jp/a"),
                                   _src("https://www.courts.go.jp/b")])
    assert {"stat.go.jp", "courts.go.jp"} <= set(doms)


def test_tertiary_on_other_go_jp_host_is_not_skipped_by_unrelated_primary():
    """Before: a primary on stat.go.jp made 'go.jp' strong and suppressed any
    tertiary on *.go.jp. Now only the same institution's domain is strong."""
    from backend.analysis import consensus as cons
    sources = [_src("https://www.stat.go.jp/a"), _src("https://www.kantei.go.jp/b", "tertiary")]
    with patch("backend.analysis.consensus.evaluate_source", side_effect=lambda s: s):
        tiers = cons._process_sources(sources).verifying_tiers
    assert SourceTier.TERTIARY in tiers
