"""
GradedFacts — pre-deploy impact replay (READ-ONLY, runs locally, never on the server).

Replays the VERIFIED threshold check of every active judgment with OLD code (deployed
main) and NEW code (branch to deploy) on the SAME stored sources, and lists every
judgment whose outcome would change. Covers all pending changes at once: tertiary not
counted, TLD fix, institution slots, Registry Batch G (each code version re-applies its
own registry via evaluate_source, exactly as in production).

Governance: REGISTRY_GOVERNANCE.md §3.2 Q4 ("which existing judgments are affected?") —
run this before deploying any change to registry.json, source dedup or the rating rules.

Workflow (old = the commit deployed on the server, new = the branch to deploy)
  0) print the read-only export command for the DB node, run it there, download the .gz
     (scp via the gate does not work; use the Jelastic dashboard file manager):
       python tools/impact_replay.py export-sql
  0b) old code in a separate worktree OUTSIDE the repo:
       git worktree add --detach ../gf_wt_old <deployed-commit>
Usage
  1) compute (once per code version; run with the repo's venv python):
       python impact_replay.py compute <repo_or_worktree> <export.jsonl> <out.json>
  2) compare:
       python impact_replay.py compare <old.json> <new.json> <report.md> <export.jsonl>
     (the export is required: it carries the stored labels; without it every flip would
      be reported as 'no label effect')
  Optional: python impact_replay.py export-local <repo> <export.jsonl>   (local DB, for a dry run)

Limits (stated in the report):
  - Sources of both models are stored mixed per judgment; the replay treats them as ONE
    list. The per-leg cap, consensus and quality gates are NOT replayed. Result = which
    judgments' threshold outcome flips, not an exact new label.
  - Titles are not stored; wire-agency detection sees excerpt only (same for old and new,
    so it does not create differences by itself).
  - Rows with supports_claim NULL (pre-migration) are not measurable and are counted apart.
"""
import json
import os
import sys
from collections import Counter


def _setup(repo):
    repo = os.path.abspath(os.path.expanduser(repo))
    os.chdir(repo)
    sys.path.insert(0, repo)
    return repo


def cmd_compute(repo, export_path, out_path):
    export_path, out_path = os.path.abspath(export_path), os.path.abspath(out_path)
    repo = _setup(repo)
    import logging
    logging.disable(logging.CRITICAL)
    from unittest.mock import patch
    from backend.analysis import consensus as cons
    from backend.analysis import rating as rt
    from backend.analysis.rating import SourceTier
    from backend.sources import evaluator as ev
    new_rule = hasattr(rt, "threshold_met")   # rule of 2026-11-30 (independent threshold, symmetric)

    results = {}
    # never write the unregistered-source tracking file during a replay
    with patch.object(ev, "_track_unregistered_source", lambda *a, **k: None):
        for line in open(export_path, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            j = json.loads(line)
            srcs = j.get("sources") or []
            # pre-migration rows (supports_claim NULL) and judgments without linked sources
            # (judgment_id NULL in evaluated_sources) cannot be replayed
            if not srcs or any(s.get("supports_claim") is None for s in srcs):
                results[j["id"]] = {"measurable": False}
                continue
            raw = [{
                "url": s.get("url") or "",
                "title": "",
                "excerpt": s.get("excerpt") or "",
                "tier": str(s.get("tier") or "tertiary").lower(),
                "is_independent": s.get("is_independent"),
                "relevance_score": float(s.get("relevance_score") or 0.0),
                "supports_claim": bool(s.get("supports_claim")),
            } for s in srcs]
            res = cons._process_sources(raw)
            _, _, _, indep_sec, tiers = tuple(res)[:5]
            if new_rule:
                ver, deb = res.verifying, res.debunking
                met, deb_met = bool(rt.threshold_met(ver)), bool(rt.threshold_met(deb))
                extra = {"independent": ver.independent, "soft_state": ver.soft_state,
                         "neutral": getattr(ver, "neutral", 0),
                         "deb_independent": deb.independent, "deb_soft_state": deb.soft_state,
                         "deb_neutral": getattr(deb, "neutral", 0)}
            else:
                met = bool(rt.verified_threshold_met(tiers, indep_sec))
                deb_met = True   # before 2026-11-30 DEBUNKED was never capped in code
                extra = {}
            results[j["id"]] = {
                "measurable": True,
                "met": met,
                "deb_met": deb_met,
                "n_verifying": len(tiers),
                "n_non_tertiary": sum(1 for t in tiers if t is not SourceTier.TERTIARY),
                "n_primary": sum(1 for t in tiers if t is SourceTier.PRIMARY),
                "indep_sec": indep_sec,
                **extra,
            }
    head = os.popen(f"git -C '{repo}' log -1 --format='%h %s'").read().strip()
    json.dump({"code": head, "results": results}, open(out_path, "w", encoding="utf-8"))
    print(f"computed {len(results)} judgments with {head}")


def cmd_compare(old_path, new_path, report_path, export_path=None):
    if not export_path:
        sys.exit("compare needs the export file: compare <old.json> <new.json> <report.md> <export.jsonl> "
                 "(without it no stored label is known and every flip would be reported as 'no label effect')")
    old, new = json.load(open(old_path)), json.load(open(new_path))
    meta = {}
    if export_path:
        for line in open(export_path, encoding="utf-8"):
            if line.strip():
                j = json.loads(line)
                meta[j["id"]] = j
    o, n = old["results"], new["results"]
    ids = sorted(set(o) & set(n))
    stats = Counter()
    down, up, other, deb_down, polarity = [], [], [], [], []
    for i in ids:
        a, b = o[i], n[i]
        m0 = meta.get(i, {})
        legs0 = {str(m0.get("claude_rating") or "").lower(), str(m0.get("mistral_rating") or "").lower()}
        if legs0 == {"verified", "debunked"}:
            # Polarity conflict: resolution changed on 2026-12-01 (own-direction sources,
            # no margin → MISSING). Not replayable (sources of both legs are stored mixed).
            polarity.append((i, str(m0.get("claim", ""))[:90].replace("|", "/"),
                             str(m0.get("rating") or "").lower(), m0.get("claude_rating"), m0.get("mistral_rating")))
        if not a["measurable"] or not b["measurable"]:   # old/new tool versions may differ
            stats["not_measurable"] += 1
            continue
        stats["measurable"] += 1
        m = meta.get(i, {})
        final = str(m.get("rating") or "").lower()
        legs = {str(m.get("claude_rating") or "").lower(), str(m.get("mistral_rating") or "").lower()}
        if final == "verified":
            stats["final_verified"] += 1
        if final == "debunked" and a.get("deb_met", True) and not b.get("deb_met", True):
            deb_down.append((i, m.get("claim", "")[:90], final, m.get("claude_rating"), m.get("mistral_rating"), a, b))
        if a["met"] == b["met"]:
            continue
        row = (i, m.get("claim", "")[:90], final, m.get("claude_rating"), m.get("mistral_rating"), a, b)
        if a["met"] and not b["met"]:
            (down if final == "verified" else other).append(row)
        elif b["met"] and not a["met"]:
            (up if "verified" in legs and final != "verified" else other).append(row)

    def fmt(rows):
        out = ["| Claim | final | Claude | Mistral | old: met / verif / non-tert / prim / indepSec / neutral | new |", "|---|---|---|---|---|---|"]
        for i, c, f, cr, mr, a, b in rows:
            out.append(f"| {c.replace('|', '/')} | {f} | {cr} | {mr} | {a['met']} / {a['n_verifying']} / {a['n_non_tertiary']} / {a['n_primary']} / {a['indep_sec']} / {a.get('neutral', '–')} | {b['met']} / {b['n_verifying']} / {b['n_non_tertiary']} / {b['n_primary']} / {b['indep_sec']} / {b.get('neutral', '–')} |")
        return "\n".join(out) if rows else "_none_"

    def fmt_pol(rows):
        if not rows:
            return "_none_"
        out = ["| Claim | final | Claude | Mistral |", "|---|---|---|---|"]
        out += [f"| {c} | {f} | {cr} | {mr} |" for _, c, f, cr, mr in rows]
        return "\n".join(out)

    rep = f"""# Impact replay — threshold check, old vs new code

- Old code: `{old['code']}`
- New code: `{new['code']}`
- Active judgments: {len(ids)} · measurable: {stats['measurable']} · not measurable (supports_claim NULL): {stats['not_measurable']}
- Of the measurable, final label VERIFIED: {stats['final_verified']}

## A. Would LOSE VERIFIED (final = verified, threshold met before, not after): {len(down)}
{fmt(down)}

## B. Could GAIN VERIFIED (a model said verified, final ≠ verified, threshold not met before, met after): {len(up)}
Upward is only a possibility: consensus and the other gates are not replayed.
{fmt(up)}

## C. Threshold flips without effect on the label (e.g. no model said verified): {len(other)}
{fmt(other)}

## D. Would LOSE DEBUNKED → MISSING (final = debunked, counter-evidence below the threshold after): {len(deb_down)}
{fmt(deb_down)}

## E. Polarity conflicts (Claude and Mistral: VERIFIED vs DEBUNKED) — review by hand: {len(polarity)}
Since 2026-12-01 each leg is weighed only by the independent sources pointing in its own
direction, and without a clear margin the result is MISSING (was SPECULATIVE). The stored
sources of both legs are mixed, so these cases cannot be replayed; re-analyse them after deploy.
{fmt_pol(polarity)}

## Limits
Sources of both models are stored mixed per judgment and replayed as one list; per-leg caps,
consensus resolution and quality gates are not replayed. Titles are not stored (wire-agency
detection sees excerpts only, identically for old and new). Read-only: no DB writes, no
registry tracking file written.
"""
    open(report_path, "w", encoding="utf-8").write(rep)
    print(f"A lose VERIFIED: {len(down)} | B could gain: {len(up)} | C no label effect: {len(other)} | "
          f"D lose DEBUNKED: {len(deb_down)} | E polarity (by hand): {len(polarity)} | "
          f"measurable {stats['measurable']}, not measurable {stats['not_measurable']}")


def cmd_export_local(repo, export_path):
    export_path = os.path.abspath(export_path)
    _setup(repo)
    from backend.db.models import EvaluatedSource, Judgment
    from backend.db.session import SessionLocal
    s = SessionLocal()
    n = 0
    with open(export_path, "w", encoding="utf-8") as f:
        for j in s.query(Judgment).filter(Judgment.is_active.is_(True)):
            srcs = s.query(EvaluatedSource).filter(EvaluatedSource.judgment_id == j.id).all()
            f.write(json.dumps({
                "id": j.id, "claim": (j.claim.text or "")[:120], "rating": j.rating.value,
                "claude_rating": j.claude_rating, "mistral_rating": j.mistral_rating,
                "sources": [{"url": x.url, "tier": x.tier.value, "is_independent": x.is_independent,
                             "relevance_score": x.relevance_score, "supports_claim": x.supports_claim,
                             "excerpt": (x.excerpt or "")[:300]} for x in srcs],
            }, ensure_ascii=False) + "\n")
            n += 1
    print(f"exported {n} active judgments")


EXPORT_SQL = (
    "SELECT row_to_json(t) FROM (SELECT j.id, left(c.text,120) AS claim, lower(j.rating::text) AS rating, "
    "j.claude_rating, j.mistral_rating, (SELECT coalesce(json_agg(json_build_object('url',s.url,"
    "'tier',s.tier::text,'is_independent',s.is_independent,'relevance_score',s.relevance_score,"
    "'supports_claim',s.supports_claim,'excerpt',left(s.excerpt,300))),'[]'::json) "
    "FROM evaluated_sources s WHERE s.judgment_id=j.id) AS sources "
    "FROM judgments j JOIN claims c ON c.id=j.claim_id WHERE j.is_active) t;"
)


def cmd_export_sql():
    print(f'psql -U webadmin gradedfacts -At -o ~/gf_impact_export.jsonl -c "{EXPORT_SQL}"')
    print("wc -l ~/gf_impact_export.jsonl && gzip -kf ~/gf_impact_export.jsonl && ls -lh ~/gf_impact_export.jsonl.gz")


if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    {"compute": cmd_compute, "compare": cmd_compare, "export-local": cmd_export_local,
     "export-sql": cmd_export_sql}[cmd](*args)
