"""Checks VALIDATION.md against the repository (validation deliverable, section 6, step 6).

1. Every link in VALIDATION.md that points into the repository is a full GitHub address on main whose path
   exists in this checkout as a file or folder, and every reference-style link has a definition.
2. The frozen evaluation sets still match the SHA-256 hashes in eval/sets/manifest.json.
3. Each figure below is counted again from its raw result file, written the way VALIDATION.md prints it,
   and looked for in VALIDATION.md. A figure that cannot be found is reported as a mismatch.

4. When section 6.2 names a pinned checkout, that commit exists, contains this file, the evaluation scripts
   and the December raw results, and its masader/ and tests/ folders are identical to commit 8110922.

No test and no model is run: the script only reads files and asks git about the pinned commit.
Run: python eval/validation_check.py          Exit code 0 and "all checks passed" when everything matches.
Writes eval/results/validation_2026-12-06/numbers_check.json.
"""
from __future__ import annotations

import glob
import hashlib
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "eval" / "results"
V = R / "validation_2026-12-06"
DOC = (ROOT / "VALIDATION.md").read_text()
REPO_URL = "https://github.com/maryamrra90-create/masader"
FLAT = re.sub(r"\s+", " ", DOC.replace("**", ""))


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p, d = k / n, 1 + z * z / n
    c, h = p + z * z / (2 * n), z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5)
    return (c - h) / d, min(1.0, (c + h) / d)


def pct(k: int, n: int) -> str:
    return f"{100 * k / n:.1f}%"


def links() -> list[dict]:
    out = []
    defs = dict(re.findall(r"^\[([^\]]+)\]:\s*(\S+)\s*$", DOC, flags=re.M))
    body = re.sub(r"^\[[^\]]+\]:.*$", "", DOC, flags=re.M)
    body = re.sub(r"```.*?```", "", body, flags=re.S)
    body = re.sub(r"`[^`\n]*`", "", body)
    used = set(re.findall(r"\]\[([^\]]+)\]", body))
    used |= {m for m in re.findall(r"(?<![\]\w])\[([^\]\[]+)\](?![\[(])", body) if m in defs or "/" in m or m.endswith((".py", ".md", ".json"))}
    for name in sorted(used):
        out.append({"check": f"link [{name}] is defined", "ok": name in defs})
    targets = set(defs.values()) | set(re.findall(r"\]\(([^)\s]+)\)", body))
    for t in sorted(targets):
        # links are full GitHub addresses on main, so that they open from the LMS copy or a PDF as well;
        # each one is mapped back to its path in this checkout and must exist, as a file (blob) or a folder (tree)
        m = re.fullmatch(re.escape(REPO_URL) + r"/(blob|tree)/main/(.+?)/?(#.*)?", t)
        if m:
            local = ROOT / m.group(2)
            out.append({"check": f"link target exists: {m.group(2)}", "ok": local.is_dir() if m.group(1) == "tree" else local.is_file()})
        elif not t.startswith("http"):
            out.append({"check": f"link is a full address, not a relative path: {t}", "ok": False})
    for name in sorted(set(defs) - used):
        out.append({"check": f"link definition [{name}] is used", "ok": False})
    return out


def frozen_sets() -> list[dict]:
    man = load(ROOT / "eval" / "sets" / "manifest.json")
    return [{"check": f"frozen set {name} matches its SHA-256 in the manifest",
             "ok": hashlib.sha256((ROOT / "eval" / "sets" / name).read_bytes()).hexdigest() == digest}
            for name, digest in man["files"].items()]


def figures() -> list[tuple[str, str]]:
    """(what it is, the text VALIDATION.md must contain), every text built from a raw file."""
    f: list[tuple[str, str]] = []

    t = load(V / "tests_run_8110922.json")
    f.append(("tests passed", f"{t['passed']} of {t['tests']} pass"))
    f.append(("tests failed and skipped", f"{len(t['failed'])} failed, {len(t['skipped'])} skipped"))
    f.append(("coverage", f"line coverage {t['line_coverage_pct']}%"))
    for suite, label in (("unit", "Unit"), ("integration", "Integration"), ("ai", "AI regression"), ("e2e", "End to end")):
        s = t["by_suite"][suite]
        f.append((f"suite {label}", f"| {s['tests']} | {s['passed']} | {s['tests'] - s['passed']} | 0 |"))
    c = load(V / "coverage.json")["totals"]
    f.append(("coverage statements", f"({c['covered_lines']:,} of {c['num_statements']:,} statements)"))

    packages: dict[str, list[int]] = {}
    for name, v in load(V / "coverage.json")["files"].items():
        parts = name.split("/")
        d = packages.setdefault("/".join(parts[:2]) if len(parts) > 2 else "masader", [0, 0])
        d[0] += v["summary"]["covered_lines"]
        d[1] += v["summary"]["num_statements"]
    for name, (cov, n) in packages.items():
        share = "100%" if cov == n else f"{100 * cov / n:.1f}%"
        f.append((f"coverage of {name}", f"| {cov} / {n} | {share} |"))
    import xml.etree.ElementTree as ET  # nosec B405 - reads the JUnit file of this repository
    suite = ET.parse(V / "junit.xml").getroot().find("testsuite")  # nosec B314
    f.append(("test time", f"| {float(suite.get('time')):.1f} s |"))
    for case in suite.iter("testcase"):
        if "e2e" in case.get("classname"):
            f.append((f"time of {case.get('name')}", f"pass, {float(case.get('time')):.1f} s"))

    q = load(V / "quality.json")
    d = q["dedup"]
    f.append(("grouping", f"Precision {d['all_pairs']['precision']:.2f}, recall {d['all_pairs']['recall']}"))
    sl, cl = d["by_language_pair"]["same_language"], d["by_language_pair"]["cross_language"]
    f.append(("grouping same language", f"({sl['tp']} of {sl['tp'] + sl['fn']})"))
    f.append(("grouping cross language", f"0.20 for Arabic and English pairs ({cl['tp']} of {cl['tp'] + cl['fn']})"))
    f.append(("corpus", f"{d['items']}-item labelled corpus ({d['true_groups']} true groups)"))
    f.append(("rule cases", f"{q['a15']['correct']} of {q['a15']['cases']} cases"))
    f.append(("clarification", f"{q['clarification']['matched']} of {q['clarification']['cases']} cases"))
    f.append(("injection", f"{q['injection']['passed']} of {q['injection']['total']} checks"))

    s = load(V / "seeded_errors.json")
    a, b = s["set_a_e3_handwritten"], s["set_b_generated_from_pipeline_report"]
    f.append(("seeded, simulated, hand-written", f"{a['caught']} of {a['seeded_total']} caught, {a['good_blocked']} of {a['good_total']} correct sentences blocked"))
    lo, hi = wilson(b["caught"], b["seeded_total"])
    f.append(("seeded, simulated, generated", f"{b['caught']} of {b['seeded_total']} caught ({lo:.3f} to {hi:.3f}), {b['good_blocked']} of {b['good_total']} blocked"))

    agg = load(V / "load_nfr1.json")["by_endpoint"]["Aggregated"]
    f.append(("load test", f"p50 {agg['p50_ms']:.0f} ms, p95 {agg['p95_ms']:.0f} ms, p99 {agg['p99_ms']:.0f} ms; {agg['requests']:,} requests, {agg['failures']} failures"))

    steps = load(V / "load_steps.json")["steps"]
    for st in steps:
        f.append((f"step load, {st['users']} users", f"| {st['users']} | {st['requests_per_s']} | {st['p50_ms']:.0f} | {st['p95_ms']:.0f} | {st['p99_ms']:.0f} | {st['failures']} |"))

    run = next(r for r in load(V / "report_time.json")["runs"] if r["sim_latency_scale"] == 60.0)
    proc = run["processing_s_from_db"]
    f.append(("burst, delivered", f"{run['status_counts']['delivered']} of {run['requests']} delivered"))
    f.append(("burst, admission to delivery", f"{min(proc)} to {max(proc)} s from admission to delivery"))
    f.append(("burst, refused first", f"{run['refused_429_at_least_once']} of {run['requests']} were first refused"))
    f.append(("burst, longest including the wait", f"longest {run['total_s']['max']:.0f} s"))

    res = load(V / "resource_summary.json")
    f.append(("memory under the burst", f"peak {res['peak_total_rss_mib']:.0f} MiB"))
    for group, label in (("api", "API"), ("workers", "workers"), ("scheduler", "scheduler"), ("redis", "Redis"), ("postgresql", "PostgreSQL")):
        f.append((f"memory of {group}", f"{label} {res['groups'][group]['peak_rss_mib']:,.0f} MiB"))
    f.append(("burst, median from first submission", f"the median was {run['total_s']['p50']:.0f} s"))
    f.append(("burst, throughput", f"10 briefs in {run['wall_s'] / 60:.1f} minutes"))
    f.append(("API CPU at 800 users", f"used {load(V / 'resource_summary_steps.json')['groups']['api']['peak_cpu_cores']} CPU cores"))

    f.append(("bandit", f"{len(load(V / 'security_bandit.json')['results'])} findings in {load(V / 'security_bandit.json')['metrics']['_totals']['loc']:,} lines"))
    deps = load(V / "security_pip_audit.json")["dependencies"]
    f.append(("pip-audit", f"{sum(len(x.get('vulns', [])) for x in deps)} known vulnerabilities in {len(deps)} packages"))

    base = load(V / "baselines.json")
    g = base["duplicate_grouping"]
    for key, label in (("no_grouping", "No grouping"), ("exact_copy", "Exact copies only"), ("same_headline", "Same headline"),
                       ("system_hashing_embedder", "Masader grouping")):
        x = g[key]
        prec = "none" if x["precision"] is None else f"{x['precision']:.2f}"
        f.append((f"baseline grouping, {label}", f"| {x['tp']} | {x['fp']} | {prec} | {x['recall']:.3f} |"))
    for set_name in ("set_a_handwritten", "set_b_generated"):
        for key, x in base["validator_simulated_mode"][set_name].items():
            f.append((f"baseline validator, {set_name}, {key}",
                      f"{x['seeded_caught']} of {x['seeded_total']} = {pct(x['seeded_caught'], x['seeded_total'])} | {x['correct_blocked']} of {x['correct_total']}"))
    for label, x in base["validator_live_saved_runs"].items():
        r_, s_ = x["rules_only"], x["system_rules_plus_claude_haiku"]
        f.append((f"baseline validator, live, {label}",
                  f"{r_['seeded_caught']} of {r_['seeded_total']} = {pct(r_['seeded_caught'], r_['seeded_total'])} | {r_['correct_blocked']} of {r_['correct_total']} | "
                  f"{s_['seeded_caught']} of {s_['seeded_total']} = {pct(s_['seeded_caught'], s_['seeded_total'])} | {s_['correct_blocked']} of {s_['correct_total']} |"))

    live = load(R / "live_eval.json")
    by = {k: v for k, v in live["judge"]["by_report"].items() if k != "HORMUZ_CORPUS"}
    sup, n = sum(v["supported"] for v in by.values()), sum(v["scored"] for v in by.values())
    lo, hi = wilson(sup, n)
    f.append(("release, supported", f"{sup} of {n} = {pct(sup, n)} ({lo:.2f} to {hi:.2f})"))
    secs = [r["report_seconds"] for r in live["real_requests"]["requests"]]
    f.append(("release, report time", f"{min(secs)} to {max(secs)} s, median {statistics.median(secs):.1f} s, {len(secs)} reports"))
    costs = [r["cost_usd"] for r in live["real_requests"]["requests"]]
    f.append(("release, cost per brief", f"US${statistics.mean(costs):.2f} per brief on average and US${max(costs):.2f} at most"))
    calls = live["spend"]["by_role_model_outcome"]
    ok = sum(x["calls"] for x in calls if x["outcome"] == "ok")
    f.append(("release, valid calls", f"{ok} of {sum(x['calls'] for x in calls)} calls"))
    rel = load(R / "live_eval_reserve.json")["baseline_relevance"]
    relevant = sum(v["relevant"] for v in rel["by_request"].values())
    f.append(("release, relevance", f"{relevant} of {rel['sentences']} = {pct(relevant, rel['sentences'])}"))
    f.append(("release, useful per brief", f"| {rel['useful_per_brief']} |"))

    so = load(R / "live_seeded_only" / "seeded_errors_live_seeded_only.json")["set_b_generated_from_pipeline_report"]
    lo, hi = wilson(so["caught"], so["seeded_total"])
    f.append(("release, seeded errors", f"{so['caught']} of {so['seeded_total']} = {pct(so['caught'], so['seeded_total'])} ({lo:.3f} to {hi:.3f})"))
    f.append(("release, wrongly blocked", f"{so['good_blocked']} of {so['good_total']} correct sentences"))

    def judged(path: Path, key: str = "judge") -> tuple[dict, dict, dict]:
        j = load(path)
        j = j["offline_validation"] if "offline_validation" in j else j
        return j[key]["requests"], j[key]["requests_judge_v1_same_assertions"], j

    v2, v1, whole = judged(R / "live_eval_reserve.json")
    lo, hi = wilson(v2["supported"], v2["assertions"])
    f.append(("ai-1.1 reserve, supported", f"{v2['supported']} of {v2['assertions']} ({lo:.2f} to {hi:.2f}) with judge v2; {v1['supported']} of {v1['assertions']} with judge v1"))
    f.append(("ai-1.1 reserve, relevant", f"{v2['relevant']} of {v2['assertions']} = {pct(v2['relevant'], v2['assertions'])}"))
    f.append(("ai-1.1 reserve, useful and empty", f"{v2['briefs_with_no_sentence']} empty | "))
    sb = whole["seeded_errors"]["set_b_generated_from_pipeline_report"]
    f.append(("ai-1.1 reserve, seeded", f"{sb['caught']} of {sb['seeded_total']} | {sb['good_blocked']} of {sb['good_total']} |"))

    v2, v1, whole = judged(R / "ai-1.2_fresh" / "live_eval_fresh.json")
    ci = v2["support_rate_ci95_bootstrap"]
    f.append(("ai-1.2 fresh, supported", f"{v2['supported']} of {v2['assertions']} = {pct(v2['supported'], v2['assertions'])} ({ci[0]:.2f} to {ci[1]:.2f})"))
    f.append(("ai-1.2 fresh, relevant and useful", f"{v2['relevant']} of {v2['assertions']} | {v2['useful_per_brief']} |"))
    sb = whole["seeded_errors"]["set_b_generated_from_pipeline_report"]
    f.append(("ai-1.2 fresh, seeded", f"{sb['caught']} of {sb['seeded_total']} | {sb['good_blocked']} of {sb['good_total']} |"))
    f.append(("ai-1.2 fresh, empty", f"{whole['real_requests']['delivered']} delivered, {v2['briefs_with_no_sentence']} empty"))

    v2, v1, whole = judged(R / "ai-1.3_fresh2" / "live_eval_fresh2.json")
    ci = v2["support_rate_ci95_bootstrap"]
    f.append(("ai-1.3 fresh2, supported", f"{v2['supported']} of {v2['assertions']} = {pct(v2['supported'], v2['assertions'])} ({ci[0]} to {ci[1]}) with judge v2; "
                                          f"{v1['supported']} of {v1['assertions']} = {pct(v1['supported'], v1['assertions'])} with judge v1"))
    f.append(("ai-1.3 fresh2, relevant and useful", f"{v2['relevant']} of {v2['assertions']} | {v2['useful_per_brief']} |"))
    st = whole["real_requests"]["statuses"]
    f.append(("ai-1.3 fresh2, briefs", f"{st['delivered']} delivered, {st['in_review']} held for review, {v2['briefs_with_no_sentence']} empty"))
    sb = whole["seeded_errors"]["set_b_generated_from_pipeline_report"]
    f.append(("ai-1.3 fresh2, seeded", f"{sb['caught']} of {sb['seeded_total']} | {sb['good_blocked']} of {sb['good_total']} |"))
    rm = whole["judge"]["removed_by_validator"]
    f.append(("ai-1.3 fresh2, removed", f"removed {rm['requests']} sentences and the judge labels {rm['judged_supported']} of them supported"))

    gate = load(R / "ai-1.3_release_gate" / "release_gate.json")
    v2, v1, whole = judged(R / "ai-1.3_release_gate" / "release_gate.json")
    ci = v2["support_rate_ci95_bootstrap"]
    f.append(("ai-1.3 gate, supported", f"{v2['supported']} of {v2['assertions']} = {pct(v2['supported'], v2['assertions'])} ({ci[0]} to {ci[1]:.2f}) with judge v2; "
                                        f"{v1['supported']} of {v1['assertions']} with judge v1"))
    f.append(("ai-1.3 gate, relevant and useful", f"{v2['relevant']} of {v2['assertions']} | {v2['useful_per_brief']} |"))
    st = whole["real_requests"]["statuses"]
    f.append(("ai-1.3 gate, briefs", f"{st['delivered']} delivered, {st['in_review']} held for review"))
    sb = whole["seeded_errors"]["set_b_generated_from_pipeline_report"]
    f.append(("ai-1.3 gate, seeded", f"{sb['caught']} of {sb['seeded_total']} | {sb['good_blocked']} of {sb['good_total']} |"))
    rm = whole["judge"]["removed_by_validator"]
    f.append(("ai-1.3 gate, removed", f"it removed {rm['requests']}, of which {rm['judged_supported']} were judged supported"))
    f.append(("ai-1.3 gate, checks", f"| ai-1.3 | {sum(gate['checks'].values())} of {len(gate['checks'])} |"))
    m = gate["measured"]
    pc = m["paired_change_vs_current"]
    f.append(("ai-1.3 gate, paired change", f"−{abs(pc['delta']) * 100:.1f} points (interval −{abs(pc['ci95'][0]) * 100:.1f} to +{pc['ci95'][1] * 100:.1f}"))
    f.append(("ai-1.3 gate, speed", f"{m['candidate']['p95_report_s']} s against {m['current']['p95_report_s']} s"))
    f.append(("ai-1.3 gate, cost", f"| US${m['current']['mean_cost_usd']:.3f} | US${m['candidate']['mean_cost_usd']:.3f} |"))
    g11 = load(R / "ai-1.1_release_gate" / "release_gate.json")
    f.append(("ai-1.1 gate, checks", f"| ai-1.1 | {sum(g11['checks'].values())} of {len(g11['checks'])} |"))
    pc = g11["measured"]["paired_change_vs_current"]
    f.append(("ai-1.1 gate, paired change", f"−{abs(pc['delta']) * 100:.1f} points (interval −{abs(pc['ci95'][0]) * 100:.1f} to −{abs(pc['ci95'][1]) * 100:.1f}"))

    # delivered briefs only, next to all scored briefs (eval/delivered_only.py)
    do = load(V / "delivered_only.json")["runs"]
    f.append(("delivered-only recount reproduces the saved figures",
              f"reproduces all {sum(r['matches_saved_figure'] for r in do.values())} saved all-scored figures"))
    fr, gt, g1 = (next(v for k, v in do.items() if k.startswith(p)) for p in
                  ("ai-1.3, second fresh set", "ai-1.3, release gate, validation", "ai-1.1, release gate, validation"))
    for name, run in (("fresh2", fr), ("gate", gt)):
        d, a, d1 = run["judge_v2"]["delivered_briefs_only"], run["judge_v2"]["all_scored_briefs"], run["judge_v1"]["delivered_briefs_only"]
        ci, w = d["ci95_bootstrap_over_requests"], d["ci95_wilson"]
        f.append((f"ai-1.3 {name}, delivered only, supported",
                  f"{d['supported']} of {d['scored']} = {pct(d['supported'], d['scored'])} ({ci[0]} to {ci[1]:.2f}) with judge v2; "
                  f"{d1['supported']} of {d1['scored']} = {pct(d1['supported'], d1['scored'])} with judge v1"))
        f.append((f"ai-1.3 {name}, delivered only, Wilson interval", f"{w[0]:.3f} to {w[1]:.3f}"))
        f.append((f"ai-1.3 {name}, delivered only, relevant and useful",
                  f"{d['relevant']} of {d['relevance_judged']} | {d['useful_per_request']} ({d['useful_per_brief']} per delivered brief) |"))
        f.append((f"ai-1.3 {name}, delivered only, briefs", f"{d['briefs']} delivered, {d['briefs_with_no_sentence']} of them empty"))
        f.append((f"ai-1.3 {name}, delivered only, relevance rate", f"{d['relevant']} of {d['relevance_judged']} = {pct(d['relevant'], d['relevance_judged'])}"))
        f.append((f"ai-1.3 {name}, all scored, relevance rate", f"{a['relevant']} of {a['relevance_judged']} = {pct(a['relevant'], a['relevance_judged'])}"))
        f.append((f"ai-1.3 {name}, all scored, briefs", f"the {d['briefs']} delivered and the {a['briefs'] - d['briefs']} held for review"))
        f.append((f"ai-1.3 {name}, section 1.1 row 10", f"{d['supported']} of {d['scored']} = {pct(d['supported'], d['scored'])} delivered only, "
                                                        f"{a['supported']} of {a['scored']} = {pct(a['supported'], a['scored'])} all scored"))
    dg = gt["judge_v2"]["delivered_briefs_only"]
    f.append(("ai-1.3 gate, delivered only, against the gate limits",
              f"{dg['supported']} of {dg['scored']} = {dg['support_rate']} with a lower bound of {dg['ci95_bootstrap_over_requests'][0]}"))
    a1, d1 = g1["judge_v2"]["all_scored_briefs"], g1["judge_v2"]["delivered_briefs_only"]
    f.append(("ai-1.1 gate, both counts", f"{a1['supported']} of {a1['scored']} to {d1['supported']} of {d1['scored']} ({d1['briefs']} of {a1['briefs']} briefs delivered)"))
    f.append(("ai-1.1 validation, relevance", f"{a1['relevant']} of {a1['relevance_judged']} = {pct(a1['relevant'], a1['relevance_judged'])}"))
    f.append(("empty briefs on the validation set", f"{a1['briefs_with_no_sentence']} of {a1['briefs']} briefs had no sentence with ai-1.1 and "
                                                    f"{gt['judge_v2']['all_scored_briefs']['briefs_with_no_sentence']} of {a1['briefs']} with ai-1.3"))
    pr = gt["paired_with_release_delivered_briefs_only"]
    held, n = pr["baseline_statuses"]["in_review"], sum(pr["baseline_statuses"].values())
    f.append(("release validation run, held briefs", f"release: {held} of {n} held in that run"))
    f.append(("release validation run, delivered briefs", f"only {n - held} of {n} briefs were delivered"))
    both = {len(r["paired_with_release_delivered_briefs_only"]["requests_delivered_and_scored_on_both_sides"]) for r in (gt, g1)}
    f.append(("requests delivered on both sides", f"Only {max(both)} request was delivered with scored sentences by both" if both == {1} else "MISMATCH"))
    f.append(("paired change, requests", f"paired on the {len(pr['requests_scored_on_both_sides'])} validation requests that have scored sentences on both sides"))

    emb = live["embeddings"]["multilingual_minilm"]["all_pairs"]
    f.append(("MiniLM embedder", f"Precision {emb['precision']}, recall {emb['recall']}"))

    dr = load(R / "drills.json")
    f.append(("drills", f"{dr['passed']} of {dr['total']} drills"))
    d1, d4, d6 = (next(x for x in dr["part1_real_stack"] if x["drill"].startswith(p)) for p in ("D1", "D4", "D6"))
    f.append(("drill D1", f"delivered {d1['resume_to_done_s']} s after recovery"))
    f.append(("drill D4", f"ready {d4['ready_after_restart_s']} s after restart"))
    f.append(("drill D6", f"delivered {d6['kill_to_done_s']} s later"))
    rs = load(R / "restore_drill.json")
    f.append(("restore drill", f"backup {rs['backup_s']} s, restore {rs['restore_s']} s"))
    cs = load(R / "compose_stack.json")
    f.append(("compose stack", f"image built in {cs['image_build_s']} s, ready {cs['stack_ready_after_s']} s after `up`"))
    f.append(("compose idle memory", f"{cs['idle_memory_mib']['total']:.0f} MiB"))
    vs = load(R / "verify_stack.json")
    f.append(("docker stack check", f"{sum(vs['checks'].values())} of {len(vs['checks'])} checks"))
    f.append(("tracing", f"{load(R / 'tracing.json')['spans_total']} spans"))

    pipe = jud = relc = 0.0
    runs = sorted(glob.glob(str(R / "**" / "live_eval*.json"), recursive=True))
    for p in runs:
        x = load(Path(p))
        pipe += x.get("spend", {}).get("total_usd") or 0
        jud += x.get("judge", {}).get("judge_cost_usd") or 0
        relc += x.get("baseline_relevance", {}).get("cost_usd") or 0
    f.append(("recorded spend", f"all {len(runs)} saved live runs: US${pipe + jud + relc:.2f} (pipeline {pipe:.2f}, judge {jud:.2f}, relevance labels {relc:.2f})"))
    return f


PINNED_NEEDS = ("VALIDATION.md", "eval/baselines.py", "perf/step_load.py", "perf/sample_resources.py", "eval/validation_check.py",
                "eval/delivered_only.py", "eval/results/validation_2026-12-06/README.md",
                "eval/results/validation_2026-12-06/tests_run_8110922.json", "eval/results/validation_2026-12-06/delivered_only.json")


def pinned_checkout() -> list[dict]:
    """The commit named by `git checkout <hash>` in section 6.2 exists, holds the evidence, and has the product code of 8110922."""
    m = re.search(r"^git checkout ([0-9a-f]{40})\b", DOC, flags=re.M)
    if not m:       # inside the pinned commit itself: its hash is written by the commit that follows it
        print("no pinned checkout named in this copy of VALIDATION.md (this is the pinned commit itself, or an older copy)")
        return []

    def git(*args: str) -> int | None:
        try:
            return subprocess.run(["git", *args], cwd=ROOT, capture_output=True).returncode
        except OSError:
            return None
    h = m.group(1)
    if git("rev-parse", "--git-dir") != 0:
        print("not a git checkout: the pinned commit was not checked")
        return []
    out = [{"check": f"pinned checkout {h[:7]} exists in this repository", "ok": git("cat-file", "-e", f"{h}^{{commit}}") == 0}]
    out += [{"check": f"pinned checkout {h[:7]} contains {path}", "ok": git("cat-file", "-e", f"{h}:{path}") == 0} for path in PINNED_NEEDS]
    out.append({"check": f"masader/ and tests/ are identical in 8110922 and {h[:7]}", "ok": git("diff", "--quiet", "8110922", h, "--", "masader", "tests") == 0})
    out.append({"check": f"the short hash {h[:7]} is the one named in section 6.4", "ok": DOC.count(f"`{h[:7]}`") >= 2})
    return out


def main() -> int:
    rows = links() + frozen_sets() + pinned_checkout()
    for what, text in figures():
        rows.append({"check": f"figure: {what}", "text": text, "ok": re.sub(r"\s+", " ", text) in FLAT})
    bad = [r for r in rows if not r["ok"]]
    for r in bad:
        print("MISMATCH", r["check"], "|", r.get("text", ""))
    out = {"what": "VALIDATION.md checked against the repository: links, frozen-set hashes, and figures recounted from raw files",
           "checks": len(rows), "passed": len(rows) - len(bad), "failed": bad, "detail": rows}
    (V / "numbers_check.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(rows) - len(bad)} of {len(rows)} checks passed")
    print("all checks passed" if not bad else "some checks failed")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
