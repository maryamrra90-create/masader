"""Why a brief came back with no finding (review of 29 Nov 2026, point 2).

One cause per empty brief, decided from what the run recorded, in this order:
  validation_removed   the writer produced sentences and the validator removed every one of them;
  feed_refused         the keyword source (GDELT) refused or rejected this request's query on its last attempt;
  no_usable_source     the keyword source answered, but no claim could be extracted: the items it returned did
                       not address the question (GDELT matches the article body and gives only the headline);
  evidence_insufficient  claims were extracted, but none had enough evidence to be written.

    python eval/empty_briefs.py eval/results/ai-1.2_fresh        # classify a saved run, write empty_briefs.json
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAUSES = ("validation_removed", "feed_refused", "no_usable_source", "evidence_insufficient")


def classify(detail: dict, method: dict, feed_ok: bool | None) -> str | None:
    """None when the brief has at least one delivered sentence."""
    counts = detail.get("assertions") or {}
    kept = sum(v for k, v in counts.items() if k != "removed")
    if kept:
        return None
    if counts.get("removed"):
        return "validation_removed"
    if feed_ok is False:
        return "feed_refused"
    if not method.get("claims"):
        return "no_usable_source"
    return "evidence_insufficient"


def answered(by_report: dict[str, dict]) -> dict:
    """How many requests got at least one sentence that is both fully supported and relevant."""
    names = [k for k in by_report if k != "HORMUZ_CORPUS"]
    yes = [k for k in names if (by_report[k].get("useful") or 0) >= 1]
    return {"requests": len(names), "with_supported_relevant_answer": len(yes), "which": yes}


def gdelt_final(calls: list[dict], order: list[str], second_pass: list[str]) -> dict[str, dict]:
    """The last GDELT call made for each request: first pass in set order, then the second pass."""
    last = {cid: calls[i] for i, cid in enumerate(order) if i < len(calls)}
    for j, cid in enumerate(second_pass):
        if len(order) + j < len(calls):
            last[cid] = calls[len(order) + j]
    return last


def from_saved(folder: Path) -> dict:
    run = json.loads(next(folder.glob("live_eval_*.json")).read_text())
    with (ROOT / "eval" / "sets" / f"{run['eval_set']}.csv").open(newline="", encoding="utf-8") as f:
        order = [r["candidate_id"] for r in csv.DictReader(f)]
    src = run["real_sources"]
    last = gdelt_final(src["sources"].get("gdelt.doc", []), order, src.get("gdelt_second_pass", []))
    rows = []
    for d in run["real_requests"]["requests"]:
        cid = d["candidate_id"]
        brief = next(folder.glob(f"live_*/brief_{cid}.json"), None)
        method = json.loads(brief.read_text())["method"] if brief else {}
        call = last.get(cid, {})
        cause = classify(d, method, call.get("ok"))
        rows.append({"request": cid, "topic": d.get("topic"), "cause": cause, "feed_ok": call.get("ok"),
                     "feed_items": call.get("fetched"), "feed_error": (call.get("error") or "")[:160] or None,
                     "candidates": method.get("candidates"), "claims": method.get("claims"), "assertions": d.get("assertions")})
    tally = {c: sum(r["cause"] == c for r in rows) for c in CAUSES}
    return {"run": run["eval_set"], "empty_briefs": sum(r["cause"] is not None for r in rows), "causes": tally,
            "answered": answered(run["judge"]["requests"]["by_report"]), "requests": rows}


if __name__ == "__main__":
    target = Path(sys.argv[1])
    result = from_saved(target)
    (target / "empty_briefs.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: result[k] for k in ("empty_briefs", "causes", "answered")}, indent=1))
    for r in result["requests"]:
        print(r["request"], r["cause"], "| feed items:", r["feed_items"], "| claims:", r["claims"], "|", r["feed_error"] or "")
