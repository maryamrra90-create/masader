"""Recompute the headline validation numbers of Masader from the raw result files.

Usage:  python recompute_headline_numbers.py <path to the unpacked masader source>  [output.json]

The script does not call any model or service. It only reads the files that the evaluation runs saved
under eval/results/ and eval/sets/, counts again, and compares each figure with the one written in the
implementation report. A figure that cannot be reproduced from the files is printed as a MISMATCH.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import statistics
import sys
from pathlib import Path


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    """Wilson 95% score interval for k successes in n trials."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (centre - half, min(1.0, centre + half))


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def main() -> int:
    root = Path(sys.argv[1])
    res = root / "eval" / "results"
    out: list[dict] = []

    def check(item: str, reported, recomputed, source: str, note: str = "") -> None:
        ok = reported == recomputed
        out.append({"item": item, "reported": reported, "recomputed": recomputed,
                    "match": ok, "source": source, "note": note})

    # 1. Frozen evaluation sets: hash every set file again and compare with the manifest.
    man = load(root / "eval" / "sets" / "manifest.json")
    for name, digest in man["files"].items():
        got = hashlib.sha256((root / "eval" / "sets" / name).read_bytes()).hexdigest()
        check(f"frozen set {name} SHA-256", digest, got, "eval/sets/manifest.json")
    got = hashlib.sha256((root / "eval" / "sets" / man["candidates_file"]).read_bytes()).hexdigest()
    check("frozen candidates file SHA-256", man["candidates_sha256"], got, "eval/sets/manifest.json")

    # 2. Automated tests, as recorded for the returned code.
    t = load(res / "tests_run_4f6c1e2.json")
    suite_sum = sum(v["tests"] for v in t["by_suite"].values())
    pass_sum = sum(v["passed"] for v in t["by_suite"].values())
    check("tests: total equals the sum of the four suites", 173, suite_sum, "eval/results/tests_run_4f6c1e2.json")
    check("tests: passed", 173, pass_sum, "eval/results/tests_run_4f6c1e2.json")
    check("tests: failed + skipped", 0, len(t["failed"]) + len(t["skipped"]), "eval/results/tests_run_4f6c1e2.json")
    check("tests: line coverage %", 93.5, t["line_coverage_pct"], "eval/results/tests_run_4f6c1e2.json")

    # 3. First final test, release ai-1.0: count the judge's labels again from the scoring sheet.
    rows = list(csv.DictReader((res / "live" / "scoring_sheet.csv").open(encoding="utf-8")))
    lab = re.compile(r"automated judge \([^)]*\):\s*(supported|partly|not supported|unsupported)", re.I)

    def label(r: dict) -> str:
        m = lab.search(r["notes"])
        return m.group(1).lower() if m else "unparsed"

    real = [r for r in rows if r["request_id"] != "HORMUZ_CORPUS"]
    corp = [r for r in rows if r["request_id"] == "HORMUZ_CORPUS"]
    sup_real = sum(label(r) == "supported" for r in real)
    part_real = sum(label(r) == "partly" for r in real)
    check("ai-1.0 final test: cited sentences on the 10 real requests", 138, len(real), "eval/results/live/scoring_sheet.csv")
    check("ai-1.0 final test: fully supported", 103, sup_real, "eval/results/live/scoring_sheet.csv")
    check("ai-1.0 final test: partly supported", 35, part_real, "eval/results/live/scoring_sheet.csv")
    check("ai-1.0 final test: support rate %", 74.6, round(100 * sup_real / len(real), 1), "eval/results/live/scoring_sheet.csv")
    check("ai-1.0 final test: Wilson 95% interval", (0.67, 0.81),
          tuple(round(x, 2) for x in wilson(sup_real, len(real))), "eval/results/live/scoring_sheet.csv")
    check("ai-1.0 final test: invented citations", 0, sum(r["invented_citation"] != "no" for r in rows),
          "eval/results/live/scoring_sheet.csv")
    check("ai-1.0 synthetic Hormuz brief: supported of scored", (22, 28),
          (sum(label(r) == "supported" for r in corp), len(corp)), "eval/results/live/scoring_sheet.csv")
    check("ai-1.0 final test: requests with a scored brief", 10, len({r["request_id"] for r in real}),
          "eval/results/live/scoring_sheet.csv")

    le = load(res / "live_eval.json")
    reqs = le["real_requests"]["requests"]
    secs = [r["report_seconds"] for r in reqs]
    costs = [r["cost_usd"] for r in reqs]
    check("ai-1.0 final test: briefs delivered", 10, sum(r["status"] == "delivered" for r in reqs), "eval/results/live_eval.json")
    check("ai-1.0 live report time, shortest and longest (s, rounded)", (12, 51), (round(min(secs)), round(max(secs))),
          "eval/results/live_eval.json")
    check("ai-1.0 live report time, median (s, rounded)", 30, round(statistics.median(secs)), "eval/results/live_eval.json")
    check("ai-1.0 recorded cost per brief, mean and max (US$)", (0.13, 0.33),
          (round(statistics.mean(costs), 2), round(max(costs), 2)), "eval/results/live_eval.json")
    calls = sum(x["calls"] for x in le["spend"]["by_role_model_outcome"])
    ok_calls = sum(x["calls"] for x in le["spend"]["by_role_model_outcome"] if x["outcome"] == "ok")
    check("ai-1.0 final-test run: model calls ok of total (pipeline calls in the report: 216)", "see note",
          "see note", "eval/results/live_eval.json", note=f"{ok_calls} ok of {calls} recorded calls, all roles incl. judge")

    # 4. Held-out reserve run, candidate ai-1.1: count from the judge's row file.
    jr = load(res / "live_reserve" / "judge_rows.json")
    d_real = [r for r in jr["delivered"] if not r["report"].upper().startswith("HORMUZ")]
    d_corp = [r for r in jr["delivered"] if r["report"].upper().startswith("HORMUZ")]
    s = sum(r["label"] == "supported" for r in d_real)
    rel = sum(bool(r["relevant"]) for r in d_real)
    useful = sum(r["label"] == "supported" and bool(r["relevant"]) for r in d_real)
    check("ai-1.1 reserve: cited sentences on the 6 held-out requests", 16, len(d_real), "eval/results/live_reserve/judge_rows.json")
    check("ai-1.1 reserve: fully supported (judge v2)", 16, s, "eval/results/live_reserve/judge_rows.json")
    check("ai-1.1 reserve: Wilson 95% interval", (0.81, 1.0), tuple(round(x, 2) for x in wilson(s, len(d_real))),
          "eval/results/live_reserve/judge_rows.json")
    check("ai-1.1 reserve: relevant to the question", 10, rel, "eval/results/live_reserve/judge_rows.json")
    check("ai-1.1 reserve: relevance Wilson 95% interval", (0.39, 0.82),
          tuple(round(x, 2) for x in wilson(rel, len(d_real))), "eval/results/live_reserve/judge_rows.json")
    check("ai-1.1 reserve: useful (supported and relevant)", 10, useful, "eval/results/live_reserve/judge_rows.json")
    v1 = [r for r in jr["delivered_judge_v1"] if not r["report"].upper().startswith("HORMUZ")]
    check("ai-1.1 reserve: same sentences under the older judge v1, supported", 11,
          sum(r["label"] == "supported" for r in v1), "eval/results/live_reserve/judge_rows.json")
    check("ai-1.1 reserve synthetic Hormuz brief: supported of scored", (23, 24),
          (sum(r["label"] == "supported" for r in d_corp), len(d_corp)), "eval/results/live_reserve/judge_rows.json")
    lr = load(res / "live_eval_reserve.json")
    rq = lr["real_requests"]["requests"]
    empty = sum(1 for r in rq if not r["assertions"])
    check("ai-1.1 reserve: briefs delivered", 6, sum(r["status"] == "delivered" for r in rq), "eval/results/live_eval_reserve.json")
    check("ai-1.1 reserve: briefs with no finding", 3, empty, "eval/results/live_eval_reserve.json")
    check("ai-1.1 reserve: useful sentences per brief, empty briefs counted", 1.67, round(useful / len(rq), 2),
          "eval/results/live_eval_reserve.json")
    check("ai-1.1 reserve: recorded spend of the run (US$)", 0.388, round(lr["spend"]["total_usd"], 3),
          "eval/results/live_eval_reserve.json")
    check("ai-1.1 reserve: calls costing more than their reservation", 0,
          lr["spend"]["calls_costing_more_than_their_reservation"], "eval/results/live_eval_reserve.json")
    br = lr["baseline_relevance"]
    check("ai-1.0 final test, judged afterwards: relevant of 138", 54, round(br["relevance_rate"] * br["sentences"]),
          "eval/results/live_eval_reserve.json")
    check("ai-1.0 final test: useful sentences per brief", 4.0, br["useful_per_brief"], "eval/results/live_eval_reserve.json")

    # 5. Seeded errors with the live support check (release ai-1.0, reported result).
    se = load(res / "live_seeded_only" / "seeded_errors_live_seeded_only.json")["set_b_generated_from_pipeline_report"]
    caught = sum(1 for x in se["seeded"] if x["caught"])
    blocked = sum(1 for x in se["good"] if x["blocked"])
    check("ai-1.0 seeded errors (live check): caught of seeded", (118, 120), (caught, len(se["seeded"])),
          "eval/results/live_seeded_only/seeded_errors_live_seeded_only.json")
    check("ai-1.0 seeded errors (live check): Wilson 95% interval", (0.94, 0.99),
          tuple(round(x, 2) for x in wilson(caught, len(se["seeded"]))),
          "eval/results/live_seeded_only/seeded_errors_live_seeded_only.json",
          note="rounding only: the bounds are 0.941 and 0.995; the report cut the upper bound to 0.99")
    check("ai-1.0 seeded errors (live check): correct sentences wrongly blocked", (7, 27), (blocked, len(se["good"])),
          "eval/results/live_seeded_only/seeded_errors_live_seeded_only.json")
    ser = lr["seeded_errors"]["set_b_generated_from_pipeline_report"]
    check("ai-1.1 seeded errors, reserve run: caught, seeded, wrongly blocked, good", (140, 140, 3, 24),
          (ser["caught"], ser["seeded_total"], ser["good_blocked"], ser["good_total"]), "eval/results/live_eval_reserve.json")

    # 6. Seeded errors with the simulated check: the saved file is a later run than the one in the report.
    sim = load(res / "seeded_errors.json")
    sb = sim["set_b_generated_from_pipeline_report"]
    check("simulated seeded errors: caught of seeded", (68, 83), (sb["caught"], sb["seeded_total"]),
          "eval/results/seeded_errors.json",
          note=f"file is from commit {sim['environment']['git_commit']} at {sim['environment']['at']}")

    # 7. Evidence rules, grouping, clarification, injection (simulated models, synthetic corpus).
    q = load(res / "quality.json")
    check("evidence rules A15: correct of cases", (20, 20), (q["a15"]["correct"], q["a15"]["cases"]), "eval/results/quality.json")
    ap = q["dedup"]["all_pairs"]
    check("origin grouping: pairwise precision, recall", (1.0, 0.636), (ap["precision"], ap["recall"]), "eval/results/quality.json")
    cl = q["dedup"]["by_language_pair"]["cross_language"]
    check("origin grouping: cross-language recall", 0.2, round(cl["tp"] / (cl["tp"] + cl["fn"]), 2), "eval/results/quality.json")
    check("clarification cases matched (re-test)", (8, 8), (q["clarification"]["matched"], q["clarification"]["cases"]),
          "eval/results/quality.json")
    check("prompt-injection checks passed (simulated extractor)", (5, 5), (q["injection"]["passed"], q["injection"]["total"]),
          "eval/results/quality.json")

    # 8. Performance, drills, restore, stack.
    ld = load(res / "load_nfr1.json")["by_endpoint"]["Aggregated"]
    check("read load, 50 users: requests, failures, p95 ms", (4438, 0, 11.0), (ld["requests"], ld["failures"], ld["p95_ms"]),
          "eval/results/load_nfr1.json")
    dr = load(res / "drills.json")
    n_pass = sum(1 for x in dr["part1_real_stack"] + dr["part2_tests"] if x["passed"])
    check("failure drills passed of run", (12, 12), (n_pass, len(dr["part1_real_stack"]) + len(dr["part2_tests"])),
          "eval/results/drills.json")
    rd = load(res / "restore_drill.json")
    check("restore drill: row counts identical and checksums verified", True,
          rd["row_counts_source"] == rd["row_counts_restored"] and rd["objects_identical_sha256"] and rd["checksums_verified"],
          "eval/results/restore_drill.json")
    cs = load(res / "compose_stack.json")
    check("Compose stack: build s, ready s, idle memory MiB", (38, 11, 770.0),
          (cs["image_build_s"], cs["stack_ready_after_s"], cs["idle_memory_mib"]["total"]), "eval/results/compose_stack.json")

    # 9. Security scans saved in the source.
    b = load(res / "security_bandit.json")
    tot = b["metrics"]["_totals"]
    check("bandit findings: high, medium, low", (0, 0, 0),
          (tot["SEVERITY.HIGH"], tot["SEVERITY.MEDIUM"], tot["SEVERITY.LOW"]), "eval/results/security_bandit.json",
          note=f"scan of {b['generated_at']}; the three later B608 notes are in the CI run, not in this file")
    pa = load(res / "security_pip_audit.json")
    vul = sum(len(d.get("vulns", [])) for d in pa["dependencies"])
    check("pip-audit: known vulnerabilities, packages", (0, 58), (vul, len(pa["dependencies"])),
          "eval/results/security_pip_audit.json")

    # 10. Release gate for candidate ai-1.1.
    rg = load(res / "ai-1.1_release_gate" / "release_gate.json")
    passed = sum(1 for v in rg["checks"].values() if v)
    check("release gate: checks passed of run, overall", (10, 12, False), (passed, len(rg["checks"]), rg["passed"]),
          "eval/results/ai-1.1_release_gate/release_gate.json")
    pc = rg["measured"]["paired_change_vs_current"]
    check("release gate: paired quality change, points", -15.5, round(100 * pc["delta"], 1),
          "eval/results/ai-1.1_release_gate/release_gate.json")

    n_ok = sum(1 for x in out if x["match"])
    for x in out:
        flag = "ok      " if x["match"] else "MISMATCH"
        print(f"{flag} {x['item']}: reported {x['reported']!r}, recomputed {x['recomputed']!r}"
              + (f"  [{x['note']}]" if x["note"] else ""))
    print(f"\n{n_ok} of {len(out)} figures reproduced from the raw files; {len(out) - n_ok} not reproduced.")
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps({"reproduced": n_ok, "checked": len(out), "rows": out}, indent=2,
                                                default=list), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
