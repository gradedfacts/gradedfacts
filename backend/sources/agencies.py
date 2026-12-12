"""
Wire-agency registry for cascade-deduplication in source independence counting.

SYMMETRY: Every entry is added regardless of the agency's political affiliation,
country of origin, or editorial line.  New agencies are always added with the
same process applied to all others — no selective exclusion.
"""

from __future__ import annotations

import re

# ---------------------------------------------------------------------------
# Registry: canonical name → tuple of common written variants.
#
# Variants must be unique across agencies (no variant may appear under two
# canonical names) so that the first-match detection is unambiguous.
# ---------------------------------------------------------------------------

# fmt: off
_AGENCIES: dict[str, tuple[str, ...]] = {
    # International wire services (independent)
    "AP":       ("Associated Press", "AP"),   # longest variant first
    "AFP":      ("AFP",),
    "Reuters":  ("Reuters",),
    # German-language wire services
    "dpa":      ("dpa",),
    "SDA":      ("SDA", "Keystone-SDA"),
    "APA":      ("APA",),                     # Österreichische Presse-Agentur
    # Other regional/national wire services
    "EFE":      ("EFE",),
    "ANSA":     ("ANSA",),
    # State agencies — listed for structural symmetry (Marc 2026-12-12: every party to an
    # armed conflict and every registered state agency is treated identically); counting
    # uses each agency's own registry classification (count_sources rule 8).
    "TASS":     ("TASS",),
    "RIA":      ("RIA Novosti",),    # bare "RIA" matches ordinary text (review 2026-12-12)
    "Ukrinform": ("Ukrinform",),
    "Anadolu":  ("Anadolu Agency", "Anadolu Ajansı", "Anadolu"),   # bare "AA" = "Auswärtiges Amt (AA)" etc.
    "BelTA":    ("BelTA",),
    "Xinhua":   ("Xinhua",),
    "Bernama":  ("Bernama",),
}
# fmt: on

# The agencies' OWN websites (Marc 2026-12-01): a page there is the agency's own reporting,
# never a "reprint" — it takes the agency's institution place and its agency place.
AGENCY_HOME_DOMAINS: dict[str, tuple[str, ...]] = {
    "AP": ("apnews.com", "ap.org"),
    "AFP": ("afp.com",),
    "Reuters": ("reuters.com",),
    "dpa": ("dpa.com", "dpa.de"),
    "SDA": ("keystone-sda.ch",),
    "APA": ("apa.at",),
    "EFE": ("efe.com",),
    "ANSA": ("ansa.it",),
    "TASS": ("tass.ru", "tass.com"),
    "RIA": ("ria.ru",),
    "Ukrinform": ("ukrinform.ua", "ukrinform.net"),
    "Anadolu": ("aa.com.tr",),
    "Xinhua": ("xinhuanet.com",),
    "Bernama": ("bernama.com",),
    "BelTA": ("belta.by",),
}
assert set(AGENCY_HOME_DOMAINS) == set(_AGENCIES)


# End of an agency name in an attribution (review finding 14, 2026-12-12): no letter, digit,
# underscore or hyphen may follow ("APA-Umfrage", "dpa-AFX" are not bylines), and "AP Photo"
# is a photo credit, not a text byline.
_END = r"(?![\w-])(?!\s+Photo\b)"


def _build_attribution_re(variants: tuple[str, ...]) -> re.Pattern[str]:
    """
    Build a regex that matches ONLY explicit attribution contexts for the
    given variant spellings.  Does NOT match a mere topic mention.

    Attribution contexts matched:
      (1) Parenthetical byline     — (dpa)  (AP)  (dpa/AFP)
      (2) Attribution keyword      — Quelle: AFP   laut Reuters   von dpa
                                     by AP   via Reuters   Source: AP
                                     laut der Nachrichtenagentur dpa
                                     berichtet die Nachrichtenagentur AP
      (3) Slash byline, left side  — "dpa/" at start or after space/pipe/paren
      (4) Slash byline, right side — "/AFP" before end/space/pipe/paren
    """
    # Sort longest variant first so "Associated Press" matches before "AP".
    alts = "|".join(re.escape(v) for v in sorted(variants, key=len, reverse=True))

    return re.compile(
        r"(?i)"
        # (1) Parenthetical: opening paren is sufficient; catches (dpa) and (dpa/AFP)
        r"\(\s*(?:" + alts + r")" + _END +
        r"|"
        # (2a) "Quelle: dpa"  /  "Source: Reuters"
        r"(?:quelle|source)\s*:\s*(?:" + alts + r")" + _END +
        r"|"
        # (2b) "laut dpa"  /  "laut der Nachrichtenagentur AFP"
        r"laut\s+(?:der\s+)?(?:nachrichtenagentur\s+)?(?:" + alts + r")" + _END +
        r"|"
        # (2c) "von dpa"  /  "by AP"  /  "via Reuters"
        r"(?:von|by|via)\s+(?:" + alts + r")" + _END +
        r"|"
        # (2d) "berichtet die Nachrichtenagentur AP"
        r"berichtet(?:\s+die)?\s+nachrichtenagentur\s+(?:" + alts + r")" + _END +
        r"|"
        # (3) Slash byline, left side: agency at start or preceded by space/pipe/paren
        r"(?:(?:^|(?<=[\s|(]))(?:" + alts + r")\s*/)"
        r"|"
        # (4) Slash byline, right side: agency after / and followed by a boundary; also the
        #     "/TASS/" dateline form ("MOSCOW, December 12. /TASS/."); "AP Photo" is a credit
        r"(?:/\s*(?:" + alts + r")(?=[\s)|/.,:;]|$)(?!\s+Photo\b))"
    )


# Pre-compiled list of (canonical_name, pattern) pairs.
# Iteration order follows _AGENCIES insertion order; first match wins.
_AGENCY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (canonical, _build_attribution_re(variants))
    for canonical, variants in _AGENCIES.items()
]


def detect_wire_agencies(title: str, excerpt: str) -> tuple[str, ...]:
    """All wire agencies explicitly attributed in the text (e.g. "(EFE/AFP)" → both), sorted
    by canonical name — independent of the order of _AGENCIES and of the byline (Marc
    2026-12-12: a mixed byline counts with the worst classification of its agencies)."""
    text = f"{title or ''} {excerpt or ''}"
    return tuple(sorted(c for c, p in _AGENCY_PATTERNS if p.search(text)))


def detect_wire_agency(title: str, excerpt: str) -> str | None:
    """
    Return the canonical wire-agency name if the source explicitly attributes
    its content to a wire agency via a byline or attribution keyword.

    Matches only clear attribution patterns (parenthetical byline, keyword
    attribution, slash byline).  Does NOT match a mere mention of the agency
    as a news topic (e.g. "Reuters published a study on ...").

    Returns None when no wire-agency attribution is found.
    """
    text = f"{title or ''} {excerpt or ''}"
    for canonical, pattern in _AGENCY_PATTERNS:
        if pattern.search(text):
            return canonical
    return None
