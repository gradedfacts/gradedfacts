"""
Wire-agency registry for cascade-deduplication in source independence counting.

SYMMETRY: Every entry is added regardless of the agency's political affiliation,
country of origin, or editorial line.  New agencies are always added with the
same process applied to all others — no selective exclusion.
"""

from __future__ import annotations

import logging
import re

logger = logging.getLogger(__name__)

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
    "Anadolu":  ("Anadolu Agency", "Anadolu Ajansı", "Anadolu"),   # bare "AA" = "Auswärtiges Amt (AA)" etc.;
                # bare "Anadolu" only as "(Anadolu)", "(…/Anadolu)" or "/Anadolu/" (_PAREN_ONLY)
    "BelTA":    ("BelTA",),
    "Xinhua":   ("Xinhua",),
    "Bernama":  ("Bernama",),
}
# fmt: on

# Variants that name other things too ("Anadolu Efes", Anadolu University, Anadolu Group):
# matched only inside parentheses or as a /…/ dateline, never after "von/by/via/laut/Quelle"
# or as a bare slash byline (review 2026-12-12).
_PAREN_ONLY: frozenset[str] = frozenset({"Anadolu"})

# Every written variant of every agency, longest first ("Associated Press" before "AP").
def _variant_re(v: str) -> str:
    """Regex for one written variant; a space matches any run of whitespace (incl. no-break)."""
    return re.escape(v).replace(r"\ ", r"\s+")


# Canonical name of a matched variant. Matched with the same case-insensitive regex logic as the
# patterns (Python's re treats Turkish I/ı/İ as case variants; str.lower() does not), so a
# matched name always maps (review 2026-12-12: "Anadolu Ajansi" raised KeyError).
_VARIANT_FULL: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"(?i)" + _variant_re(v)), c) for c, vs in _AGENCIES.items() for v in vs]
_AGENCY_WORDS: frozenset[str] = frozenset(v.lower() for vs in _AGENCIES.values() for v in vs)
_ALL_ALTS = "|".join(_variant_re(v) for v in sorted({v for vs in _AGENCIES.values() for v in vs},
                                                  key=len, reverse=True))

# URLs are not bylines: "https://tass.ru/…", "…/efe/123.html", "example.com/dpa/",
# "lavanguardia.com/vida/efe" (review 2026-12-12). They are removed before matching; a URL
# ends at a parenthesis so that "(https://x.de)(dpa)" keeps its byline. A bare domain (no
# scheme, no www.) must end in a lowercase ASCII ending that is not an agency name, so that a
# byline glued to a sentence ("erklärte er.dpa/TASS", "Moskau.TASS/dpa", "St.Gallen/SDA") is
# kept. Bare domains are checked token by token in Python: linear in the text length (a regex
# over the whole text was quadratic on long dotted tokens, review 2026-12-12).
_SCHEME_URL_RE = re.compile(r"(?i)(?:https?://|www\.)[^\s()]+")
_TOKEN_RE = re.compile(r"[^\s()\[\]]+")
_DOMAIN_LABEL_RE = re.compile(r"[\w-]+")


def _strip_bare_domain(m: re.Match[str]) -> str:
    tok = m.group(0)
    slash = tok.find("/")
    if slash <= 0:
        return tok
    head = tok[:slash]
    start = len(head)
    while start > 0 and (head[start - 1].isalnum() or head[start - 1] in "._-"):
        start -= 1
    labels = head[start:].lstrip(".-").split(".")
    if len(labels) < 2 or not all(_DOMAIN_LABEL_RE.fullmatch(x) for x in labels):
        return tok
    tld = labels[-1]
    if not (len(tld) >= 2 and tld.isascii() and tld.isalpha() and tld.islower()) or tld in _AGENCY_WORDS:
        return tok
    return tok[:start] + " "


def _strip_urls(text: str) -> str:
    return _TOKEN_RE.sub(_strip_bare_domain, _SCHEME_URL_RE.sub(" ", text))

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
      (4) Slash byline, right side — "/AFP" before end/space/pipe/paren/,;:/final "." (not after a digit)
      (5) Dateline                 — "MOSCOW, December 12. /TASS/."  "Kyiv /Ukrinform/"
    Variants in _PAREN_ONLY are used only in (1) directly before ")" or "/", in (4) directly
    before ")" and in (5).
    """
    def _alts(vs) -> str:
        # Longest variant first so "Associated Press" matches before "AP".
        return "|".join(_variant_re(v) for v in sorted(vs, key=len, reverse=True))

    alts = _alts(variants)
    free = [v for v in variants if v not in _PAREN_ONLY]
    paren_only = [v for v in variants if v in _PAREN_ONLY]
    parts = [
        # (5) Dateline: whitespace or start, then /AGENCY/
        r"(?:^|(?<=\s))/\s*(?:" + alts + r")\s*/",
    ]
    if paren_only:
        # (1) for _PAREN_ONLY variants: only directly before ")" or "/" — "(Anadolu)",
        #     "(Anadolu/dpa)", not "(Anadolu Efes)" or "(Anadolu University)"
        parts.append(r"\(\s*(?:" + _alts(paren_only) + r")\s*(?=[)/])")
        # (4) for _PAREN_ONLY variants: only as the last name inside parentheses, "(dpa/Anadolu)"
        parts.append(r"(?<!\d)/\s*(?:" + _alts(paren_only) + r")\s*(?=\))")
    if free:
        fa = _alts(free)
        parts += [
            # (1) Parenthetical: opening paren is sufficient; catches (dpa) and (dpa/AFP)
            r"\(\s*(?:" + fa + r")" + _END,
            # (2a) "Quelle: dpa"  /  "Source: Reuters"
            r"(?:quelle|source)\s*:\s*(?:" + fa + r")" + _END,
            # (2b) "laut dpa"  /  "laut der Nachrichtenagentur AFP"
            r"laut\s+(?:der\s+)?(?:nachrichtenagentur\s+)?(?:" + fa + r")" + _END,
            # (2c) "von dpa"  /  "by AP"  /  "via Reuters"
            r"(?:von|by|via)\s+(?:" + fa + r")" + _END,
            # (2d) "berichtet die Nachrichtenagentur AP"
            r"berichtet(?:\s+die)?\s+nachrichtenagentur\s+(?:" + fa + r")" + _END,
            # (3) Slash byline, left side: agency at start or preceded by space/pipe/paren
            r"(?:(?:^|(?<=[\s|(\[]))(?:" + fa + r")\s*/)",
            # (4) Slash byline, right side, written together ("picture alliance/dpa"): "/AFP"
            #     followed by space, ")", "]", "|", ",", ";", ":", "!", "?", a quote, "…", a
            #     sentence-ending "." (not "AFP.com") or the end; not after a digit ("2020/AP");
            #     "AP Photo" is a photo credit. Chains of several agencies: _CHAIN_RE
            r"(?:(?<![\d\s])/\s*(?:" + fa + r")(?=[\s)\]|,;:!?\"'»”…]|\.(?!\w)|$)(?!\s+Photo\b))",
            # (4b) Spaced slash ("dpa / AFP"): only before space, ")", "|" or the end, so that
            #      "path /AFP, text" is not a byline
            r"(?:(?<=\s)/\s*(?:" + fa + r")(?=\s|\)|$|\|)(?!\s+Photo\b))",
        ]
    return re.compile(r"(?i)" + "|".join(parts))


# A chain of two or more agency names ("dpa/TASS", "dpa / TASS.", "(AFP/Xinhua/dpa)", "[dpa/TASS]",
# "(AFP, dpa)", "dpa + TASS", "AFP & dpa", "dpa und TASS") is a byline whatever stands before or
# after it: every name in it is detected (review 2026-12-12; a mixed byline counts with its
# worst agency, rule 8, so no name may be lost). Each name must stand alone ("dpa-AFX",
# "AP Photo" are not names here) and must not be the start of a domain ("AFP.com", "TASS.ru");
# "TASS.Der Kreml" (missing space) is a name.
_NAME = r"(?:" + _ALL_ALTS + r")" + _END + r"(?!\.(?-i:[a-z]{2,})\b)"
_SEP = r"(?:\s*[/,+&]\s*|\s+(?:und|and)\s+)"
_CHAIN_RE = re.compile(r"(?i)(?<![\w-])" + _NAME + r"(?:" + _SEP + _NAME + r")+")
_NAME_RE = re.compile(r"(?i)(?<![\w-])" + _NAME)


def _canonical(name: str) -> str | None:
    for rx, canonical in _VARIANT_FULL:
        if rx.fullmatch(name):
            return canonical
    return None


def _chain_agencies(text: str) -> set[str]:
    found: set[str] = set()
    for m in _CHAIN_RE.finditer(text):
        for n in _NAME_RE.finditer(m.group(0)):
            c = _canonical(n.group(0))
            if c is None:          # never raise inside an analysis; should not happen
                logger.warning("[AGENCY] unmapped agency name %r in %r", n.group(0), m.group(0))
            else:
                found.add(c)
    return found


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
    text = _strip_urls(f"{title or ''} {excerpt or ''}")
    found = {c for c, p in _AGENCY_PATTERNS if p.search(text)} | _chain_agencies(text)
    return tuple(sorted(found))


def detect_wire_agency(title: str, excerpt: str) -> str | None:
    """
    Return the canonical wire-agency name if the source explicitly attributes
    its content to a wire agency via a byline or attribution keyword.

    Matches only clear attribution patterns (parenthetical byline, keyword
    attribution, slash byline).  Does NOT match a mere mention of the agency
    as a news topic (e.g. "Reuters published a study on ...").

    Returns None when no wire-agency attribution is found.
    """
    found = set(detect_wire_agencies(title, excerpt))
    for canonical in _AGENCIES:          # first in _AGENCIES order, as before
        if canonical in found:
            return canonical
    return None
