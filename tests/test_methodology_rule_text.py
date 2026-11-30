"""Methodology page must describe the independent-threshold rule (RULE_VERSION 2.0).

Guards against the page drifting back to the old rule text
(Debunked >= 2, tertiary cap, non-independent primary downgraded to secondary).
"""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOCALES = ROOT / "frontend" / "locales"
TEMPLATE = ROOT / "frontend" / "templates" / "methodology.html"
KEYS = [
    "rating_verified_p", "rating_debunked_p", "rating_missing_p",
    "independence_p3", "rule3", "rule5", "rule9", "pipeline_li3",
]
LOCALE_DIRS = sorted(p.parent.name for p in LOCALES.glob("*/translation.json"))


def _meth(loc):
    return json.loads((LOCALES / loc / "translation.json").read_text(encoding="utf-8"))["methodology"]


def test_all_22_locales_present():
    assert len(LOCALE_DIRS) == 22


@pytest.mark.parametrize("loc", LOCALE_DIRS)
def test_rule_keys_present_and_filled(loc):
    m = _meth(loc)
    for k in KEYS:
        assert m.get(k), f"{loc}: methodology.{k} missing"
        assert not re.search(r"\{[VDSM]\}", m[k]), f"{loc}: placeholder left in {k}"


@pytest.mark.parametrize("loc", LOCALE_DIRS)
def test_rule3_uses_locale_labels(loc):
    m = _meth(loc)
    for label_key in ("rating_verified_label", "rating_debunked_label"):
        label = re.sub(r"<[^>]+>", "", m[label_key]).strip()
        assert label in m["rule3"], f"{loc}: rule3 does not use {label_key}"


def test_english_describes_symmetric_independent_threshold():
    m = _meth("en")
    assert "at least 3 relevant independent sources" in m["rule3"]
    assert "same threshold in both directions" in m["rule3"]
    assert "at least three relevant independent sources" in m["rating_debunked_p"]
    assert "never count" in m["rule5"]


def test_old_rule_text_gone():
    old = ["Debunked requires at least 2", "Tertiary cap",
           "downgraded to secondary weight"]
    texts = [TEMPLATE.read_text(encoding="utf-8")]
    texts += [json.dumps(_meth("en"))]
    for t in texts:
        for phrase in old:
            assert phrase not in t


def test_template_fallback_matches_english():
    html = TEMPLATE.read_text(encoding="utf-8")
    m = _meth("en")
    for k in KEYS:
        assert m[k] in html, f"SSR fallback for methodology.{k} out of sync with en"


def test_keys_with_markup_render_as_html():
    """A key whose text contains tags must have data-i18n-target="html",
    otherwise the client sets textContent and shows the raw <strong>."""
    html = TEMPLATE.read_text(encoding="utf-8")
    for loc in LOCALE_DIRS:
        m = _meth(loc)
        for k in KEYS:
            if "<" in m[k]:
                tag = re.search(r'<\w+[^>]*data-i18n="methodology\.' + k + r'"[^>]*>', html)
                assert tag, k
                assert 'data-i18n-target="html"' in tag.group(0), f"{k} contains markup ({loc})"
