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
    ("RIA", False), ("Ukrinform", False), ("Anadolu", False), ("Xinhua", False), ("Bernama", False),
    ("BelTA", False),
])
def test_agency_classification(agency, independent):
    entry = eng._agency_entry(agency)
    assert eng.independence_bool(entry["is_independent"]) is independent
    assert entry["tier"] in ("secondary", "tertiary")   # corporate agency sites are tertiary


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


# ── 2026-12-12: state agencies of conflict parties treated identically; mixed bylines ──

@pytest.mark.parametrize("byline", ["TASS", "RIA Novosti", "Ukrinform", "Anadolu", "Anadolu Agency", "Xinhua", "Bernama", "BelTA"])
def test_state_agency_reprints_never_count(byline):
    c = eng.count_sources([_reprint("https://www.zeit.de/a", byline)])
    assert c.verifying == ThresholdCount(), byline


@pytest.mark.parametrize("byline", ["EFE/AFP", "AFP/EFE", "dpa/TASS", "TASS/dpa"])
def test_mixed_byline_with_a_not_independent_agency_never_counts(byline):
    c = eng.count_sources([_reprint("https://www.zeit.de/a", byline)])
    assert c.verifying == ThresholdCount(), byline


def test_mixed_byline_of_independent_agencies_counts_once_and_takes_both_places():
    srcs = [_reprint("https://www.zeit.de/a", "dpa/AFP"),
            _reprint("https://www.spiegel.de/b", "AFP"),
            _reprint("https://www.faz.net/c", "dpa")]
    c = eng.count_sources(srcs)
    # dpa/AFP takes both agency places, or AFP and dpa take one each: two counted either way
    assert c.verifying.independent == 2


def test_detect_wire_agencies_is_order_independent():
    from backend.sources.agencies import detect_wire_agencies
    assert detect_wire_agencies("", "Madrid (EFE/AFP) - x") == detect_wire_agencies("", "Madrid (AFP/EFE) - x") == ("AFP", "EFE")


def test_corporate_agency_sites_are_tertiary():
    from backend.sources.registries import lookup_source_all_registries as lk
    for d in ("dpa.com", "dpa.de", "ap.org", "keystone-sda.ch"):
        assert lk(f"https://{d}/")["tier"] == "tertiary", d
    for d in ("apnews.com", "apa.at", "ansa.it", "efe.com", "tass.ru"):
        assert lk(f"https://{d}/")["tier"] == "secondary", d



@pytest.mark.parametrize("text", ["Laut APA-Umfrage steigt x", "Foto: by AP Photo/John Doe", "von dpa-AFX berichtet",
                                  "(dpa-AFX) Frankfurt", "(AP Photo/Jane Doe)"])
def test_attribution_false_positives_are_not_bylines(text):
    from backend.sources.agencies import detect_wire_agencies
    assert detect_wire_agencies("", text) == ()


@pytest.mark.parametrize("text,expected", [("Berlin (dpa) - x", ("dpa",)), ("(dpa/AFP) x", ("AFP", "dpa")),
                                           ("laut APA", ("APA",)), ("(AP) - x", ("AP",)), ("Quelle: AFP", ("AFP",))])
def test_real_bylines_still_detected(text, expected):
    from backend.sources.agencies import detect_wire_agencies
    assert detect_wire_agencies("", text) == expected



@pytest.mark.parametrize("text", ["Berlin (dpa) - Das Auswärtige Amt (AA) teilte mit", "laut AA", "Quelle: AA",
                                  "American Airlines (AA)", "eine Folgenabschätzung (RIA)", "(Ria Formosa)",
                                  "von Ria", "(Reuters/AP Photo)", "dpa/AP Photo"])
def test_review_false_positives(text):
    from backend.sources.agencies import detect_wire_agencies
    found = detect_wire_agencies("", text)
    assert "Anadolu" not in found and "RIA" not in found and "AP" not in found, (text, found)


def test_dpa_with_auswaertiges_amt_still_counts():
    c = eng.count_sources([_reprint("https://www.zeit.de/a", "dpa") | {"excerpt": "Berlin (dpa) - Das Auswärtige Amt (AA) teilte mit"}])
    assert c.verifying.independent == 1


@pytest.mark.parametrize("text", ["MOSCOW, December 12. /TASS/. The ministry said", "Moskau /TASS/ - x"])
def test_tass_slash_dateline(text):
    from backend.sources.agencies import detect_wire_agencies
    assert detect_wire_agencies("", text) == ("TASS",)


def test_every_compromised_domain_is_not_independent_in_the_registry():
    # _as_agency reads only registry.json; the compromised-institution registry must agree.
    import json
    from pathlib import Path
    from backend.sources.independence_registry import lookup
    src = json.loads((Path(__file__).resolve().parents[1] / "backend/sources/registries/registry.json")
                     .read_text(encoding="utf-8"))["sources"]
    offenders = [e["domain"] for e in src if lookup("https://" + e["domain"] + "/")
                 and eng.independence_bool(e["is_independent"])]
    assert offenders == []



# ── Review 2026-12-12 (third round): URLs and "Anadolu Efes" are not bylines ──

@pytest.mark.parametrize("text", [
    "Berlin (dpa) - Quelle des Videos: https://tass.ru/politika/123",
    "Madrid (dpa) - https://www.lavanguardia.com/internacional/20261212/efe/123.html",
    "Berlin (dpa) - siehe https://example.com/dpa/",
    "Berlin (dpa) - path /AFP, text",
    "Berlin (dpa) - Saison 2020/AP",
    "Istanbul (dpa) - Der Spielmacher wurde von Anadolu Efes verpflichtet.",
    "Istanbul (dpa) - signed by Anadolu Efes", "Istanbul (dpa) - via Anadolu Efes",
])
def test_urls_and_other_anadolus_are_not_bylines(text):
    from backend.sources.agencies import detect_wire_agencies
    assert detect_wire_agencies("", text) == ("dpa",), text


def test_dpa_reprint_with_a_tass_url_still_counts():
    c = eng.count_sources([_reprint("https://www.zeit.de/a", "dpa")
                           | {"excerpt": "Berlin (dpa) - Quelle des Videos: https://tass.ru/politika/123"}])
    assert c.verifying.independent == 1


@pytest.mark.parametrize("text,expected", [
    ("Ankara (Anadolu) - x", ("Anadolu",)), ("Ankara (dpa/Anadolu) - x", ("Anadolu", "dpa")),
    ("von Anadolu Agency", ("Anadolu",)), ("laut Anadolu Ajansı", ("Anadolu",)),
    ("MOSCOW, December 12. /TASS/. x", ("TASS",)), ("Kyiv /Ukrinform/ x", ("Ukrinform",)),
    ("Ankara /Anadolu/ x", ("Anadolu",)), ("(Reuters/AP Photo)", ("Reuters",)), ("(dpa/AFP) x", ("AFP", "dpa")),
])
def test_bylines_after_the_url_fix(text, expected):
    from backend.sources.agencies import detect_wire_agencies
    assert detect_wire_agencies("", text) == expected, text



# ── Review 2026-12-12 (fourth round) ──

@pytest.mark.parametrize("text,expected", [
    ("Quelle: dpa/TASS.", ("TASS", "dpa")), ("Foto: dpa/TASS, Archiv", ("TASS", "dpa")),
    ("dpa/AFP: Berlin", ("AFP", "dpa")), ("Quelle: dpa/AFP.", ("AFP", "dpa")), ("Quelle: AFP/EFE;", ("AFP", "EFE")),
    ("Text(https://x.de)(dpa) - y", ("dpa",)),
    ("(Anadolu) x", ("Anadolu",)), ("(Anadolu/dpa) x", ("Anadolu", "dpa")),
    ("Quelle: dpa/AFP.com", ("dpa",)), ("(dpa / TASS)", ("TASS", "dpa")),
])
def test_punctuated_bylines_keep_every_agency(text, expected):
    from backend.sources.agencies import detect_wire_agencies
    assert detect_wire_agencies("", text) == expected, text


def test_dpa_tass_reprint_with_a_full_stop_never_counts():
    c = eng.count_sources([_reprint("https://www.zeit.de/a", "dpa") | {"excerpt": "Moskau - x. Quelle: dpa/TASS."}])
    assert c.verifying == ThresholdCount()


@pytest.mark.parametrize("text", [
    "Shane Larkin (Anadolu Efes) scored 30", "(Anadolu University)", "(Anadolu Efes/Fenerbahce)",
    "siehe example.com/news/efe", "lavanguardia.com/vida/efe",
])
def test_other_anadolus_and_bare_domain_paths_are_not_bylines(text):
    from backend.sources.agencies import detect_wire_agencies
    assert detect_wire_agencies("", text) == (), text



# ── Review 2026-12-12 (fifth round): agency chains, glued bylines, table of forms ──

from backend.sources.agencies import detect_wire_agencies as _dwa

_NI_AGENCIES = {"TASS": "TASS", "RIA": "RIA Novosti", "Xinhua": "Xinhua", "Anadolu": "Anadolu",
                "Ukrinform": "Ukrinform", "Bernama": "Bernama", "BelTA": "BelTA"}
_SEPS = ["/", " / ", "/ ", " /"]
_BEFORE = ["", "Quelle: ", "Foto: ", "(", "[", "Text. ", "Text.", "erklärte er.", "x | "]
_AFTER = ["", ".", ",", ";", ":", "!", "?", ")", "]", '"', "»", "”", "…", "...", " Berlin", ".Der Kreml", " -"]


@pytest.mark.parametrize("canon,name", sorted(_NI_AGENCIES.items()))
def test_two_agency_chains_keep_the_not_independent_agency(canon, name):
    misses = []
    for sep in _SEPS:
        for before in _BEFORE:
            for after in _AFTER:
                for text in (before + "dpa" + sep + name + after, before + name + sep + "dpa" + after):
                    found = _dwa("", text)
                    if not {"dpa", canon} <= set(found):
                        misses.append((text, found))
    assert not misses, misses[:10]


@pytest.mark.parametrize("canon,name", sorted(_NI_AGENCIES.items()))
def test_three_agency_chains_keep_the_middle_agency(canon, name):
    for text in (f"dpa/{name}/AFP", f"(dpa/{name}/AFP)", f"Quelle: dpa/{name}/AFP.", f"(AFP / {name} / dpa),",
                 f"[dpa/{name}/AFP]", f"Text.dpa/{name}/AFP"):
        assert {"dpa", canon, "AFP"} <= set(_dwa("", text)), text


@pytest.mark.parametrize("after", ["", ".", ",", ";", ":", "!", "?", ")", "]", '"', "»", "…", " Berlin", " -"])
@pytest.mark.parametrize("form", ["Berlin (dpa{a}", "Quelle: dpa{a}", "laut dpa{a}", "von dpa{a}", "via dpa{a}",
                                  "Foto: picture alliance/dpa{a}", "Text [dpa/{a}"])
def test_single_agency_forms(form, after):
    text = form.replace("{a}", after if not form.startswith("Berlin (") else ")" + after)
    if form.startswith("Text [dpa/"):
        text = "Text [dpa/x" + after
    assert "dpa" in _dwa("", text), text


@pytest.mark.parametrize("text", [
    # earlier review negatives
    "Laut APA-Umfrage steigt x", "Foto: by AP Photo/John Doe", "von dpa-AFX berichtet", "(dpa-AFX) Frankfurt",
    "(AP Photo/Jane Doe)", "American Airlines (AA)", "eine Folgenabschätzung (RIA)", "(Ria Formosa)", "von Ria",
    "Shane Larkin (Anadolu Efes) scored 30", "(Anadolu University)", "(Anadolu Efes/Fenerbahce)",
    "von Anadolu Efes", "via Anadolu Efes", "siehe example.com/news/efe", "lavanguardia.com/vida/efe",
    "https://tass.ru/politika/123", "https://www.lavanguardia.com/internacional/20261212/efe/123.html",
    "path /AFP, text", "Saison 2020/AP", "ca.20/AP", "Nr.3/dpa",
])
def test_negatives_from_all_review_rounds(text):
    assert _dwa("", text) == (), text


@pytest.mark.parametrize("text,expected", [
    ("erklärte er.dpa/TASS", ("TASS", "dpa")), ("Berichtete.dpa/TASS", ("TASS", "dpa")),
    ("Moskau.TASS/dpa", ("TASS", "dpa")), ("bzw.AFP/TASS", ("AFP", "TASS")),
    ("St.Gallen/SDA", ("SDA",)), ("Co.KG/dpa", ("dpa",)), ("z.B./dpa", ("dpa",)), ("U.S./AP", ("AP",)),
    ("(Reuters/AP Photo)", ("Reuters",)), ("dpa/AP Photo", ("dpa",)),
    ("MOSCOW, December 12. /TASS/.", ("TASS",)), ("Kyiv /Ukrinform/ x", ("Ukrinform",)),
    ("(Keystone-SDA)", ("SDA",)), ("(APA/dpa)", ("APA", "dpa")), ("(BelTA/TASS)", ("BelTA", "TASS")),
    ("Quelle: dpa/AFP.com", ("dpa",)), ("Text(https://x.de)(dpa) - y", ("dpa",)),
    ("dpa/TASS.ru", ("dpa",)), ("Quelle: dpa/TASS.Der Kreml", ("TASS", "dpa")),
    # single "word/agency" stays a byline by design (photo credit "picture alliance/dpa")
    ("Foto: picture alliance/dpa", ("dpa",)),
])
def test_glued_and_special_bylines(text, expected):
    assert _dwa("", text) == expected, text



# ── 2026-12-12 (sixth round, own checks): Turkish I, whitespace in names, more separators, speed ──

@pytest.mark.parametrize("text,canon", [
    ("dpa/Anadolu Ajansi", "Anadolu"), ("dpa/ANADOLU AJANSI", "Anadolu"), ("dpa/ANADOLU AJANSİ", "Anadolu"),
    ("dpa/Anadolu Ajansı", "Anadolu"), ("dpa/Associated Press", "AP"), ("dpa/Associated  Press", "AP"),
    ("dpa/ASSOCIATED PRESS", "AP"), ("dpa/KEYSTONE-SDA", "SDA"), ("dpa/ria novosti", "RIA"),
    ("dpa/RIA Novosti", "RIA"), ("von Associated Press", "AP"),
])
def test_names_with_case_and_whitespace_variants_never_raise(text, canon):
    assert {"dpa", canon} <= set(_dwa("", text)) or (canon in _dwa("", text) and "dpa" not in text), text


@pytest.mark.parametrize("canon,name", sorted(_NI_AGENCIES.items()))
@pytest.mark.parametrize("sep", [", ", " + ", " & ", " und ", " and ", ",", "\n/\n"])
def test_other_chain_separators_keep_the_not_independent_agency(canon, name, sep):
    for text in (f"(dpa{sep}{name})", f"Quelle: dpa{sep}{name}.", f"({name}{sep}AFP{sep}dpa)"):
        assert {"dpa", canon} <= set(_dwa("", text)), text


@pytest.mark.parametrize("text", ["a." * 20000, "abc.def." * 5000, "a-" * 20000, "x.y" * 10000 + " z",
                                  "a." * 20000 + "/dpa", "dpa/" * 5000, "dpa, " * 5000, "a" * 50000])
def test_detection_is_fast_on_pathological_input(text):
    import time
    t0 = time.perf_counter()
    _dwa("", text)
    assert time.perf_counter() - t0 < 1.0, len(text)


@pytest.mark.parametrize("text,expected", [
    ('"lavanguardia.com/vida/efe"', ()), ("siehe:example.com/news/efe", ()), ("ansa.it/x", ()), ("efe.com/x", ()),
    ("münchen.de/dpa", ()), ("dpa/AFP.de", ("dpa",)),
])
def test_bare_domains_after_the_linear_rewrite(text, expected):
    assert _dwa("", text) == expected, text
