"""The AI release gate (proposal Section 9, "How a new version is tested before release"), run once for the D-29
change (writer v1.2, extractor v1.2, support v1.1, rules-1.4.0) against the version it replaces (ai-1.0). Since
29 Nov 2026 the candidate's name and versions are read from config/ (active.yaml, routing.yaml and the rule
version in code), and a result file is used only if this run wrote it and the evaluation exited 0.

Steps, in the proposal's order; every step records its result, and the gate result is saved even when it fails:
  1. offline evaluation on the validation set: eval/live_eval.py with EVAL_SET=validation (live Claude, real
     sources, the seeded-error test and the judge);
  2. shadow / canary as a replay rehearsal: the development requests run end to end on the candidate (the
     proposal's default for a one-person prototype: a deployment rehearsal, not evidence of quality for users);
  3. rollback rehearsal: config/active.yaml is pointed back at the previous prompt versions in a copy of config/,
     every prompt of that version loads, and a simulated report runs through all eight stages on it;
  4. the thresholds of the four risk groups, each compared with the stored result of the current version.

    MODEL_MODE=live python eval/release_gate.py      # run by the live-eval workflow with eval_set=release_gate

Output: eval/results/release_gate.json (and the live_validation / live_development result folders).
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))                      # run as a script: make the masader package importable
RES = ROOT / "eval" / "results"
CURRENT = {"name": "ai-1.0 (writer v1.1, extractor v1.1, support v1.0, rules-1.3.0)",
           "validation": RES / "live_validation_run1" / "live_eval_validation.json",
           "seeded": RES / "live_seeded_only" / "live_eval_seeded_only.json"}
PREVIOUS_PROMPTS = {"extractor": "extractor.en.v1.1", "writer": "writer.en.v1.1", "support": "support.en.v1.0"}


def active_version() -> dict:
    """The candidate under test, read from the configuration the run uses (never typed into this file)."""
    from masader.rules.evidence_rules import RULE_VERSION
    active = yaml.safe_load((ROOT / "config" / "active.yaml").read_text())
    routing = yaml.safe_load((ROOT / "config" / active.get("routing", "routing.yaml")).read_text())
    prompts = {role: r["prompt"] for role, r in routing["roles"].items()}
    label = (f"{active['release']} (writer {prompts['writer'].split('.')[-2]}.{prompts['writer'].split('.')[-1]}, "
             f"extractor {prompts['extractor'].split('.')[-2]}.{prompts['extractor'].split('.')[-1]}, "
             f"support {prompts['support'].split('.')[-2]}.{prompts['support'].split('.')[-1]}, {RULE_VERSION}, judge v2)")
    return {"release": active["release"], "rules": RULE_VERSION, "rules_in_active_yaml": active.get("rules_version"),
            "prompts": prompts, "label": label}


def fresh_result(path: Path, started: float, returncode: int) -> dict:
    """The results of THIS run, or an error. A file written before the run started is an older run's output and
    is never read as this run's result; a failed evaluation is an error even when it left a file behind."""
    if returncode != 0:
        return {"error": f"live_eval.py exited {returncode}; no result is taken from this run"}
    if not path.exists():
        return {"error": f"live_eval.py exited {returncode} without results"}
    if path.stat().st_mtime < started:
        return {"error": f"{path.name} is older than this run (stale file from an earlier run); not used"}
    return json.loads(path.read_text())


def run_live(eval_set: str) -> dict:
    env = dict(os.environ, EVAL_SET=eval_set)
    started = time.time() - 1
    r = subprocess.run([sys.executable, str(ROOT / "eval" / "live_eval.py")], env=env, text=True)
    return fresh_result(RES / f"live_eval_{eval_set}.json", started, r.returncode)


def rollback_rehearsal() -> dict:
    """Point a copy of config/ at the previous prompt versions and run one simulated report on it."""
    tmp = Path(tempfile.mkdtemp(prefix="masader-rollback-"))
    shutil.copytree(ROOT / "config", tmp, dirs_exist_ok=True)
    routing = yaml.safe_load((tmp / "routing.yaml").read_text())
    for role, version in PREVIOUS_PROMPTS.items():
        routing["roles"][role]["prompt"] = version
    (tmp / "routing.yaml").write_text(yaml.safe_dump(routing, sort_keys=False))
    code = ("import sys, json; sys.path.insert(0, 'eval'); sys.path.insert(0, '.');"
            "from masader import config; from masader.gateway import prompts;"
            "[prompts.load(r, v['prompt']) for r, v in config.routing()['roles'].items()];"
            "from common import prepare, client_and_key, run_report;"
            "prepare(); c, k = client_and_key();"
            "rid = run_report(c, k, {'topic': 'Shipping through the Strait of Hormuz', 'questions': ['What happened?'],"
            " 'from': '2026-10-12', 'to': '2026-10-19', 'geography': ['OMN'], 'purpose': 'eval'});"
            "print(json.dumps({'report_id': rid}))")
    env = dict(os.environ, CONFIG_DIR=str(tmp), MODEL_MODE="simulated")
    r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
    ok = r.returncode == 0
    return {"passed": ok, "prompts_switched_back_to": PREVIOUS_PROMPTS,
            "detail": (r.stdout.strip().splitlines() or [""])[-1][:300] if ok else (r.stderr or r.stdout)[-800:]}


def security_tests() -> dict:
    """Prompt-injection, syndication, reliability-rule and input-policy / redaction tests (all must pass)."""
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests/unit/test_rules_a15.py", "tests/unit/test_text_and_redact.py",
                        "tests/unit/test_dedup_corpus.py"], cwd=ROOT, capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or [""])[-1]
    bandit = json.loads((RES / "security_bandit.json").read_text()) if (RES / "security_bandit.json").exists() else {}
    high = sum(1 for x in bandit.get("results", []) if x.get("issue_severity") in ("HIGH", "CRITICAL"))
    return {"passed": r.returncode == 0, "pytest": last, "bandit_high_or_critical": high}


def _rate_by_request(d: dict, judge_key: str) -> dict[str, tuple[int, int]]:
    j = d.get("judge", {})
    src = j.get(judge_key) if judge_key in j else j
    rows = (src or {}).get("by_report", {})
    return {k: (v["supported"], v["scored"]) for k, v in rows.items() if k != "HORMUZ_CORPUS"}


def paired_delta(cand: dict[str, tuple[int, int]], base: dict[str, tuple[int, int]]) -> dict:
    """Paired whole-request bootstrap of the change in support rate (candidate minus current), same requests."""
    import random
    common = sorted(set(cand) & set(base))
    if not common:
        return {"requests": 0}
    rng = random.Random(20261128)

    def rate(rs, keys):
        k = sum(rs[x][0] for x in keys)
        n = sum(rs[x][1] for x in keys)
        return k / n if n else 0.0
    deltas = []
    for _ in range(2000):
        s = [rng.choice(common) for _ in common]
        deltas.append(rate(cand, s) - rate(base, s))
    deltas.sort()
    return {"requests": len(common), "delta": round(rate(cand, common) - rate(base, common), 3),
            "ci95": [round(deltas[50], 3), round(deltas[1949], 3)]}


def report_stats(d: dict) -> dict:
    reqs = [r for r in d.get("real_requests", {}).get("requests", []) if r.get("report_seconds") is not None]
    secs = sorted(r["report_seconds"] for r in reqs)
    costs = [r["cost_usd"] for r in reqs if r.get("cost_usd") is not None]
    p95 = secs[min(len(secs) - 1, int(0.95 * len(secs)))] if secs else None
    return {"reports": len(reqs), "p95_report_s": p95, "mean_cost_usd": round(sum(costs) / len(costs), 4) if costs else None}


def expected_ids(eval_set: str) -> list[str]:
    with (ROOT / "eval" / "sets" / f"{eval_set}.csv").open(newline="", encoding="utf-8") as f:
        return [row["candidate_id"] for row in csv.DictReader(f)]


def delivery_check(requests: list[dict] | None, expected: list[str], outcome: str = "delivered") -> dict:
    """Every expected request must appear exactly once with the expected outcome.

    An empty or short result list fails: a request that produced no result is a failed delivery, not a pass.
    """
    seen: dict[str, list[str]] = {}
    for r in requests or []:
        seen.setdefault(str(r.get("candidate_id")), []).append(str(r.get("status")))
    missing = [i for i in expected if i not in seen]
    duplicated = [i for i in expected if len(seen.get(i, [])) > 1]
    unexpected = sorted(i for i in seen if i not in expected)
    wrong = {i: seen[i][0] for i in expected if len(seen.get(i, [])) == 1 and seen[i][0] != outcome}
    passed = bool(expected) and not (missing or duplicated or unexpected or wrong)
    return {"passed": passed, "expected": len(expected), "missing": missing, "duplicated": duplicated,
            "unexpected_ids": unexpected, "wrong_outcome": wrong}


def main() -> dict:
    started = dt.datetime.now(dt.UTC)
    version = active_version()
    out: dict = {"what": f"AI release gate (proposal Section 9) for candidate {version['release']}",
                 "started": started.isoformat(timespec="seconds"),
                 "candidate": version["label"], "candidate_version": version, "current": CURRENT["name"]}
    gate_started = time.time() - 1
    cand = run_live("validation")
    out["offline_validation"] = {k: cand.get(k) for k in ("real_requests", "judge", "seeded_errors", "spend") if k in cand}
    dev = run_live("development")
    delivery = delivery_check(dev.get("real_requests", {}).get("requests"), expected_ids("development"))
    out["replay_rehearsal_development"] = {"statuses": dev.get("real_requests", {}).get("statuses"),
                                           "delivery_check": delivery,
                                           "note": "deployment rehearsal on recorded development requests, not evidence of "
                                                   "quality for real users (proposal Section 9)"}
    out["rollback_rehearsal"] = rollback_rehearsal()
    out["security_tests"] = security_tests()

    base = json.loads(CURRENT["validation"].read_text()) if CURRENT["validation"].exists() else {}
    base_seeded = json.loads(CURRENT["seeded"].read_text()) if CURRENT["seeded"].exists() else {}
    j = cand.get("judge", {}).get("requests", {})
    seeded_b = cand.get("seeded_errors", {}).get("set_b_generated_from_pipeline_report", {})
    cs, bs = report_stats(cand), report_stats(base)
    # the current version was scored by judge v1 only, so the paired change uses judge v1 on both sides
    delta = paired_delta(_rate_by_request({"judge": {"x": {"by_report": _v1_by_report(gate_started)}}}, "x"),
                         _rate_by_request(base, "_"))
    new_results = "error" not in cand and "error" not in dev
    out["run_errors"] = {k: v["error"] for k, v in (("validation", cand), ("development", dev)) if "error" in v}
    low = (j.get("support_rate_ci95_bootstrap") or [None])[0]
    checks = {
        "evidence: both evaluations produced new results in this run": new_results,
        "quality: support rate >= 0.90 (judge v2, validation set)": (j.get("support_rate") or 0) >= 0.90,
        "quality: lower 95% bound >= 0.85": (low or 0) >= 0.85,
        "quality: change from current above -5 points (paired, judge v1 on both)": bool(delta.get("ci95")) and delta["ci95"][0] > -0.05,
        "quality: invented citations = 0": j.get("invented_citations") == 0,
        "quality: seeded-error detection >= 95%": (seeded_b.get("detection_rate") or 0) >= 0.95,
        "quality: reliability-rule tests 100%": out["security_tests"]["passed"],
        "latency: p95 report time < 10 min": (cs["p95_report_s"] or 1e9) < 600,
        "latency: no more than 15% slower than current": bool(bs["p95_report_s"]) and (cs["p95_report_s"] or 1e9) <= 1.15 * bs["p95_report_s"],
        "cost: mean cost per report <= 20% above current": bool(bs["mean_cost_usd"]) and (cs["mean_cost_usd"] or 1e9) <= 1.2 * bs["mean_cost_usd"],
        "security: injection, syndication, policy and redaction tests pass": out["security_tests"]["passed"],
        "deployment: replay rehearsal delivered every report": delivery["passed"],
        "deployment: rollback rehearsal passed": out["rollback_rehearsal"]["passed"],
    }
    out["measured"] = {"support_rate": j.get("support_rate"), "ci95": j.get("support_rate_ci95_bootstrap"),
                       "paired_change_vs_current": delta, "seeded_detection": seeded_b.get("detection_rate"),
                       "seeded_false_block": seeded_b.get("false_block_rate"),
                       "current_seeded": base_seeded.get("seeded_errors", {}).get("set_b_generated_from_pipeline_report", {}).get("detection_rate"),
                       "candidate": cs, "current": bs}
    out["checks"] = checks
    out["passed"] = all(checks.values())
    out["decision"] = ("promote: every threshold met" if out["passed"] else
                       "not promoted as a release: " + "; ".join(k for k, v in checks.items() if not v) +
                       ". The change stays on its branch configuration; the result is recorded as it is.")
    out["finished"] = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
    (RES / "release_gate.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({"passed": out["passed"], "checks": checks}, indent=1))
    return out


def _v1_by_report(since: float = 0.0) -> dict:
    p = RES / "live_validation" / "judge_rows.json"
    if not p.exists() or p.stat().st_mtime < since:      # an older run's rows are not this run's evidence
        return {}
    rows = json.loads(p.read_text()).get("delivered_judge_v1", [])
    out: dict = {}
    for r in rows:
        if r["label"] in ("supported", "partly", "not_supported", "no_citation"):
            d = out.setdefault(r["report"], {"supported": 0, "scored": 0})
            d["scored"] += 1
            d["supported"] += r["label"] == "supported"
    return out


if __name__ == "__main__":
    main()
