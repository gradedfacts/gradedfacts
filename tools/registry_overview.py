"""
Regenerate registry_uebersicht.md (human-readable registry overview) from registry.json.

Mandatory after every registry change (GradedFacts_TODO, PRIO 1b). Run from the repo root
with the repo's venv:

    python tools/registry_overview.py [output.md]

Default output: registry_uebersicht.md in the repo root. Blacklisted domains are checked
with the real is_*_url() predicates and listed in an appendix; they are not registry entries.
"""
import inspect
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from backend.sources import evaluator as ev  # noqa: E402


def _ind(v):
    if v is True:
        return "I"
    if v == "neutral":
        return "neutral"
    return "NI"


def _esc(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def build() -> str:
    src = json.loads((REPO / "backend/sources/registries/registry.json").read_text(encoding="utf-8"))["sources"]
    reg = "backend/sources/registries/registry.json"
    h, subj = subprocess.run(["git", "-C", str(REPO), "log", "-1", "--format=%h|%s", "--", reg],
                             capture_output=True, text=True).stdout.strip().split("|", 1)
    dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", reg],
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        h += " + uncommitted changes"
    preds = [(n, f) for n, f in inspect.getmembers(ev, inspect.isfunction)
             if n.startswith("is_") and n.endswith("_url")]
    hits = [e["domain"] for e in src if any(f(f"https://{e['domain']}/") for _, f in preds)]
    out = ["# Registry-Übersicht / Registry overview", "",
           f"Generated from `backend/sources/registries/registry.json` (commit `{h}`, {subj}) — **{len(src)} entries**. "
           "Do not edit by hand; regenerate with `tools/registry_overview.py`.", "",
           "Columns: domain · independence (I = independent, NI = not independent, neutral) · institution_type · name. "
           "For NI entries the `affiliation_note` is shown below the row.", ""]
    if hits:
        out.append(f"**Blacklisted domains:** WARNING — registry entries matched by a blacklist predicate: {', '.join(hits)}.")
    else:
        out.append(f"**Blacklisted domains:** none of the registry entries is blacklisted — checked at generation time with "
                   f"the real `is_*_url()` predicates (all {len(preds)} blacklists) and enforced by "
                   "`tests/test_evaluator.py::TestBlacklistsNeverOverlapRegistry`. The blacklists themselves are listed "
                   "separately in the appendix, each marked BLACKLISTED; they are not registry entries.")
    out += ["", ""]
    for tier in ("primary", "secondary", "tertiary"):
        rows = sorted((e for e in src if e.get("tier") == tier), key=lambda e: e["domain"])
        c = {"I": 0, "NI": 0, "neutral": 0}
        for e in rows:
            c[_ind(e.get("is_independent"))] += 1
        out += [f"## {tier.capitalize()} ({len(rows)}) — I {c['I']} · NI {c['NI']} · neutral {c['neutral']}", "",
                "| domain | I/NI/neutral | institution_type | name |", "|---|---|---|---|"]
        for e in rows:
            i = _ind(e.get("is_independent"))
            out.append(f"| `{e['domain']}` | {i} | {e.get('institution_type') or '—'} | {_esc(e.get('name', ''))} |")
            if i == "NI" and e.get("affiliation_note"):
                out.append(f"| | ↳ *note:* {_esc(e['affiliation_note'])} | | |")
        out.append("")
    out += ["## Appendix — blacklists (`backend/sources/evaluator.py`), not registry entries", "",
            "| domain | status | list |", "|---|---|---|"]
    for name, val in vars(ev).items():
        if name.startswith("_") and name.endswith("_BLACKLIST") and isinstance(val, (set, frozenset, list, tuple)):
            out += [f"| `{d}` | BLACKLISTED | {name} |" for d in sorted(val)]
    out += ["", "Plus: any host containing `mastodon.` is treated as social media (`is_social_media_url`)."]
    return "\n".join(out).replace("\r", "") + "\n"


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Regenerate registry_uebersicht.md from registry.json.")
    ap.add_argument("output", nargs="?", default=str(REPO / "registry_uebersicht.md"),
                    help="output file (default: registry_uebersicht.md in the repo root)")
    args = ap.parse_args()
    dst = Path(args.output)
    dst.write_text(build(), encoding="utf-8")
    print(f"written {dst}")
