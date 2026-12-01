"""Second review follow-ups (2026-12-01): old-rule note version check, FQDN trailing dot,
rating names consistent between badge and methodology, new consensus note in all locales."""
import json
from pathlib import Path

import pytest
from jinja2 import Environment

ROOT = Path(__file__).resolve().parents[1]
LOCALES = sorted(ROOT.glob("frontend/locales/*/translation.json"))
COND = '((judgment.prompt_version or "0") | string).split(".")[0] | int(0) < 2'


@pytest.mark.parametrize("version,is_old", [
    (None, True), ("", True), ("1.0", True), ("1.9", True), ("garbage", True),
    ("2.0", False), ("2", False), ("2.1", False), ("10", False), ("10.0", False),
    ("2.0.1", False), ("1.5.3", True), ("nan", True), ("inf", True), (2, False), (1.0, True),
])
def test_old_rule_note_version_check_is_numeric(version, is_old):
    tpl = (ROOT / "frontend/templates/partials/result.html").read_text(encoding="utf-8")
    assert COND in tpl
    expr = Environment().compile_expression(COND)
    assert bool(expr(judgment={"prompt_version": version})) is is_old


def test_old_rule_note_has_no_date():
    for p in LOCALES:
        note = json.loads(p.read_text(encoding="utf-8"))["result"]["old_rule_note"]
        assert "2026" not in note, p


@pytest.mark.parametrize("host", ["rt.com.", "https://rt.com./news", "WWW.RT.COM."])
def test_independence_registry_matches_fqdn_with_trailing_dot(host):
    from backend.sources.independence_registry import lookup
    assert lookup(host) is not None
    assert lookup(host) == lookup("rt.com")


def test_source_registry_matches_fqdn_with_trailing_dot():
    from backend.sources.registries import lookup_source_all_registries
    plain = lookup_source_all_registries("https://www.bpb.de/x")
    assert plain is not None
    assert lookup_source_all_registries("https://www.bpb.de./x") == plain


@pytest.mark.parametrize("p", LOCALES, ids=lambda p: p.parent.name)
def test_methodology_rating_names_match_badge(p):
    d = json.loads(p.read_text(encoding="utf-8"))
    for r in ("verified", "speculative", "debunked", "missing"):
        assert d["methodology"][f"rating_{r}_label"] == d["trust"][r]
        assert d["methodology"][f"rating_{r}_label"].lower() == d["rating"][r].lower()


@pytest.mark.parametrize("p", LOCALES, ids=lambda p: p.parent.name)
def test_polarity_conflict_missing_note_present(p):
    d = json.loads(p.read_text(encoding="utf-8"))
    assert d["consensus"]["polarity_conflict_missing"]
    assert d["trust"]["missing"] in d["consensus"]["polarity_conflict_missing"]
    # kept for judgments stored before 2026-12-01
    assert d["consensus"]["polarity_margin_not_met"]


def test_api_fallback_for_new_note():
    from backend import api
    src = Path(api.__file__).read_text(encoding="utf-8")
    assert '"consensus.polarity_conflict_missing"' in src


def test_methodology_no_single_model_marking_claim():
    en = json.loads((ROOT / "frontend/locales/en/translation.json").read_text(encoding="utf-8"))
    assert "single-model judgment" not in en["methodology"]["pipeline_li3"]
    assert "capped at Speculative" not in en["methodology"]["tier_tertiary_p"]
