"""tools/impact_replay.py — pre-deploy impact replay (REGISTRY_GOVERNANCE §3.2 Q4)."""
import importlib.util
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("impact_replay", ROOT / "tools" / "impact_replay.py")
ir = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ir)


def _s(url, tier, sup=True, indep=True):
    return {"url": url, "tier": tier, "is_independent": indep, "relevance_score": 0.9,
            "supports_claim": sup, "excerpt": ""}


def _write_export(path):
    rows = [
        {"id": "bbc", "claim": "bbc twice", "rating": "verified", "claude_rating": "verified",
         "mistral_rating": "verified",
         "sources": [_s("https://www.bbc.com/a", "SECONDARY"), _s("https://www.bbc.co.uk/b", "SECONDARY"),
                     _s("https://www.reuters.com/c", "SECONDARY")]},
        {"id": "eu", "claim": "eu three", "rating": "speculative", "claude_rating": "verified",
         "mistral_rating": "speculative",
         "sources": [_s("https://www.ecb.europa.eu/a", "PRIMARY"), _s("https://curia.europa.eu/b", "PRIMARY"),
                     _s("https://www.ombudsman.europa.eu/c", "PRIMARY")]},
        {"id": "old", "claim": "pre-migration", "rating": "verified", "claude_rating": None,
         "mistral_rating": None, "sources": [_s("https://www.reuters.com/a", "SECONDARY", sup=None)]},
    ]
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")


def test_compute_uses_current_code_and_keeps_cwd(tmp_path):
    exp, out = tmp_path / "e.jsonl", tmp_path / "o.json"
    _write_export(exp)
    cwd = os.getcwd()
    try:
        ir.cmd_compute(str(ROOT), str(exp), str(out))
    finally:
        os.chdir(cwd)
    res = json.loads(out.read_text())["results"]
    assert res["old"] == {"measurable": False}
    assert res["bbc"]["n_verifying"] == 2 and res["bbc"]["met"] is False   # same institution once
    assert res["eu"]["n_primary"] == 3 and res["eu"]["met"] is True         # three EU institutions


def test_compute_does_not_write_tracking_file(tmp_path):
    from backend.sources import evaluator as ev
    before = ev._NEW_SOURCES_PATH.read_bytes() if ev._NEW_SOURCES_PATH.exists() else None
    exp, out = tmp_path / "e.jsonl", tmp_path / "o.json"
    exp.write_text(json.dumps({"id": "u", "claim": "c", "rating": "verified", "claude_rating": "verified",
                               "mistral_rating": None,
                               "sources": [_s("https://never-registered-domain-xyz.example/a", "TERTIARY")]}) + "\n")
    cwd = os.getcwd()
    try:
        ir.cmd_compute(str(ROOT), str(exp), str(out))
    finally:
        os.chdir(cwd)
    after = ev._NEW_SOURCES_PATH.read_bytes() if ev._NEW_SOURCES_PATH.exists() else None
    assert before == after


def test_compare_classifies_flips(tmp_path):
    exp = tmp_path / "e.jsonl"
    _write_export(exp)
    r = lambda met: {"measurable": True, "met": met, "n_verifying": 3, "n_non_tertiary": 3, "n_primary": 0, "indep_sec": 0}
    old = {"code": "old", "results": {"bbc": r(True), "eu": r(False), "old": {"measurable": False}}}
    new = {"code": "new", "results": {"bbc": r(False), "eu": r(True), "old": {"measurable": False}}}
    (tmp_path / "old.json").write_text(json.dumps(old))
    (tmp_path / "new.json").write_text(json.dumps(new))
    ir.cmd_compare(str(tmp_path / "old.json"), str(tmp_path / "new.json"), str(tmp_path / "r.md"), str(exp))
    rep = (tmp_path / "r.md").read_text(encoding="utf-8")
    assert "## A. Would LOSE VERIFIED (final = verified, threshold met before, not after): 1" in rep
    assert "## B. Could GAIN VERIFIED" in rep and "): 1\n" in rep.split("## B.")[1].split("\n")[0] + "\n"
    assert "not measurable (supports_claim NULL): 1" in rep


def test_export_sql_is_read_only(capsys):
    ir.cmd_export_sql()
    out = capsys.readouterr().out.upper()
    assert "SELECT" in out
    for word in ("INSERT", "UPDATE ", "DELETE", "DROP", "ALTER", "TRUNCATE"):
        assert word not in out
