"""Support rate over delivered briefs only, next to the rate over every scored brief (validation deliverable,
sections 3.3 and 3.4).

The proposal defines the support rate on DELIVERED reports. The live evaluation scored every brief that
finished the pipeline, including briefs that were held for review and never delivered. This script counts
both populations from the saved per-sentence judge labels, so the two figures can be reported side by side:

  all_scored_briefs      every brief the judge scored (delivered or held for review): the figure the live
                         evaluation and the release gate printed
  delivered_briefs_only  briefs whose saved status is "delivered"

For each population and each judge version it gives supported / scored, a Wilson 95% interval, the
whole-request bootstrap interval of the proposal (same method and seed as eval/live_eval.py), relevant
sentences, and useful (supported and relevant) sentences per brief of that population and per request made
(a brief held for review gives the requester nothing). The synthetic corpus brief is left out.

For the two release-gate runs it also states how many requests could enter a paired comparison with the
published release if only briefs delivered on BOTH sides were counted (the gate's paired check counts every
scored brief on both sides).

No model is called: the script only reads eval/results/**/judge_rows.json and the run files beside them.
Run: python eval/delivered_only.py          Writes eval/results/delivered_only.json.
"""
from __future__ import annotations

import json
import random

from common import RESULTS, save

SCORED = ("supported", "partly", "not_supported", "no_citation")
RUNS = {   # label -> (run file, per-sentence judge labels), both under eval/results/
    "ai-1.1, development, run 46254996508": ("ai-1.1_development/live_eval_development.json", "ai-1.1_development/live_development/judge_rows.json"),
    "ai-1.1, release gate, development": ("ai-1.1_release_gate/live_eval_development.json", "ai-1.1_release_gate/live_development/judge_rows.json"),
    "ai-1.1, release gate, validation, run 46255925367": ("ai-1.1_release_gate/live_eval_validation.json", "ai-1.1_release_gate/live_validation/judge_rows.json"),
    "ai-1.1, held-out reserve, run 46256994852": ("live_eval_reserve.json", "live_reserve/judge_rows.json"),
    "ai-1.2, first fresh set, run 46273754587": ("ai-1.2_fresh/live_eval_fresh.json", "ai-1.2_fresh/live_fresh/judge_rows.json"),
    "ai-1.3, second fresh set, run 46283886217": ("ai-1.3_fresh2/live_eval_fresh2.json", "ai-1.3_fresh2/live_fresh2/judge_rows.json"),
    "ai-1.3, release gate, development": ("ai-1.3_release_gate/live_eval_development.json", "ai-1.3_release_gate/live_development/judge_rows.json"),
    "ai-1.3, release gate, validation, run 46286401046": ("ai-1.3_release_gate/live_eval_validation.json", "ai-1.3_release_gate/live_validation/judge_rows.json"),
}


def rate(rows: list[dict]) -> tuple[int, int]:
    scored = [r for r in rows if r["label"] in SCORED]
    return sum(r["label"] == "supported" for r in scored), len(scored)


def wilson(k: int, n: int, z: float = 1.96) -> list[float] | None:
    if not n:
        return None
    p, d = k / n, 1 + z * z / n
    c, h = p + z * z / (2 * n), z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5)
    return [round(max(0.0, (c - h) / d), 3), round(min(1.0, (c + h) / d), 3)]


def bootstrap(by_brief: dict[str, list[dict]]) -> list[float] | None:
    """Whole-request bootstrap, as eval/live_eval.py::_boot (2000 resamples, seed 20261128)."""
    briefs = list(by_brief.values())
    if not briefs:
        return None
    rng = random.Random(20261128)
    rates = []
    for _ in range(2000):
        k, n = rate([r for rows in (rng.choice(briefs) for _ in briefs) for r in rows])
        if n:
            rates.append(k / n)
    rates.sort()
    return [round(rates[int(0.025 * len(rates))], 3), round(rates[int(0.975 * len(rates)) - 1], 3)] if rates else None


def summary(rows: list[dict], briefs: list[str], requests: int) -> dict:
    by_brief: dict[str, list[dict]] = {b: [] for b in briefs}
    for r in rows:
        if r["report"] in by_brief:
            by_brief[r["report"]].append(r)
    kept = [r for rows_ in by_brief.values() for r in rows_]
    k, n = rate(kept)
    judged = [r for r in kept if r.get("relevant") is not None]
    useful = sum(r["label"] == "supported" and r.get("relevant") is True for r in kept)
    return {"briefs": len(briefs), "briefs_with_no_sentence": sum(not v for v in by_brief.values()),
            "supported": k, "scored": n, "support_rate": round(k / n, 3) if n else None,
            "ci95_wilson": wilson(k, n), "ci95_bootstrap_over_requests": bootstrap(by_brief),
            "relevant": sum(r["relevant"] is True for r in judged), "relevance_judged": len(judged),
            "useful_supported_and_relevant": useful, "useful_per_brief": round(useful / len(briefs), 2) if briefs else None,
            "useful_per_request": round(useful / requests, 2)}


GATE_BASELINE = "live_validation_run1/live_eval_validation.json"    # release ai-1.0 on the validation set, judge v1
GATE_RUNS = ("ai-1.1, release gate, validation, run 46255925367", "ai-1.3, release gate, validation, run 46286401046")


def paired_delivered_only(candidate_rows: list[dict], candidate_status: dict[str, str]) -> dict:
    """Requests that both the release and the candidate delivered, with scored sentences on both sides (judge v1)."""
    base = json.loads((RESULTS / GATE_BASELINE).read_text())
    base_status = {r["candidate_id"]: r["status"] for r in base["real_requests"]["requests"]}
    base_counts = {k: (v["supported"], v["scored"]) for k, v in base["judge"]["by_report"].items() if k in base_status}
    cand_counts = {b: rate([r for r in candidate_rows if r["report"] == b]) for b in candidate_status}
    scored_both = sorted(b for b in candidate_status if base_counts.get(b, (0, 0))[1] and cand_counts[b][1])
    delivered_both = [b for b in scored_both if base_status[b] == "delivered" and candidate_status[b] == "delivered"]
    return {"baseline_run": f"eval/results/{GATE_BASELINE}",
            "baseline_statuses": {s: sum(v == s for v in base_status.values()) for s in sorted(set(base_status.values()))},
            "requests_scored_on_both_sides": scored_both,
            "requests_delivered_and_scored_on_both_sides": delivered_both,
            "counts_on_those_requests": {b: {"release_supported_of_scored": list(base_counts[b]),
                                             "candidate_supported_of_scored": list(cand_counts[b])} for b in delivered_both},
            "note": "the release gate's paired change is computed over requests_scored_on_both_sides, held briefs included; "
                    "with fewer than two requests delivered on both sides no paired interval can be given"}


def main() -> dict:
    out = {"what": "support rate over delivered briefs only, next to the rate over every scored brief; counted from saved "
                   "judge labels, no model call",
           "definition": "the proposal (M5) defines the support rate on delivered reports; a brief held for review is not delivered",
           "runs": {}}
    for label, (run_file, rows_file) in RUNS.items():
        run = json.loads((RESULTS / run_file).read_text())
        rows = json.loads((RESULTS / rows_file).read_text())
        status = {r["candidate_id"]: r["status"] for r in run["real_requests"]["requests"]}
        everyone, delivered = list(status), [b for b, s in status.items() if s == "delivered"]
        entry = {"run_file": f"eval/results/{run_file}", "judge_rows": f"eval/results/{rows_file}", "status_by_request": status}
        for judge, key in (("judge_v2", "delivered"), ("judge_v1", "delivered_judge_v1")):
            sentences = [r for r in rows.get(key, []) if r["report"] in status]      # leaves out the synthetic corpus brief
            entry[judge] = {"all_scored_briefs": summary(sentences, everyone, len(everyone)),
                            "delivered_briefs_only": summary(sentences, delivered, len(everyone))}
        if label in GATE_RUNS:
            v1 = [r for r in rows.get("delivered_judge_v1", []) if r["report"] in status]
            entry["paired_with_release_delivered_briefs_only"] = paired_delivered_only(v1, status)
        saved = run["judge"]["requests"]
        entry["matches_saved_figure"] = (entry["judge_v2"]["all_scored_briefs"]["supported"], entry["judge_v2"]["all_scored_briefs"]["scored"]) == (saved["supported"], saved["assertions"])
        out["runs"][label] = entry
        a, d = entry["judge_v2"]["all_scored_briefs"], entry["judge_v2"]["delivered_briefs_only"]
        print(f"{label}: all scored {a['supported']}/{a['scored']}, delivered only {d['supported']}/{d['scored']} "
              f"({len(delivered)} of {len(everyone)} briefs delivered), matches saved figure: {entry['matches_saved_figure']}")
    save("delivered_only", out)
    return out


if __name__ == "__main__":
    main()
