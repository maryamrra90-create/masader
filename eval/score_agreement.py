"""Two-person scoring of live briefs (proposal M5): agreement between the scorers and with the judge.

Two people label the same random sample of delivered sentences independently, each in their own copy of the sheet
written by eval/live_eval.py (live_<set>/human_scoring/sheet_scorer_A.csv and sheet_scorer_B.csv), using only the
evidence pack beside it. Then:

    python eval/score_agreement.py eval/results/live_reserve/human_scoring

prints and saves human_scoring/agreement.json: each scorer's fully supported rate, raw agreement and Cohen's kappa
between the two, and agreement of each with the automated judge (whose labels are in the key file the scorers do
not see). Labels: supported / partly / not supported (anything else is counted as unscored).
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

LABELS = ("supported", "partly", "not supported")


def _norm(x: str) -> str | None:
    x = (x or "").strip().lower().replace("_", " ")
    return x if x in LABELS else None


def read_sheet(p: Path) -> dict[int, str | None]:
    with open(p, newline="") as f:
        rows = list(csv.reader(f))
    return {int(r[0]): _norm(r[3]) for r in rows[1:] if r and r[0].isdigit()}


def kappa(a: list[str], b: list[str]) -> float | None:
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b, strict=True)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in LABELS)
    return round((po - pe) / (1 - pe), 3) if pe < 1 else 1.0


def main(folder: str) -> dict:
    d = Path(folder)
    a, b = read_sheet(d / "sheet_scorer_A.csv"), read_sheet(d / "sheet_scorer_B.csv")
    with open(d / "judge_key_do_not_show_scorers.csv", newline="") as f:
        judge = {int(r["item"]): _norm(r["judge_label"]) for r in csv.DictReader(f)}
    both = [i for i in a if a[i] and b.get(i)]
    out = {"items": len(a), "scored_by_both": len(both),
           "scorer_A_supported_rate": round(sum(a[i] == "supported" for i in both) / len(both), 3) if both else None,
           "scorer_B_supported_rate": round(sum(b[i] == "supported" for i in both) / len(both), 3) if both else None,
           "agreement_A_B": round(sum(a[i] == b[i] for i in both) / len(both), 3) if both else None,
           "kappa_A_B": kappa([a[i] for i in both], [b[i] for i in both]),
           "agreement_A_judge": round(sum(a[i] == judge.get(i) for i in both) / len(both), 3) if both else None,
           "agreement_B_judge": round(sum(b[i] == judge.get(i) for i in both) / len(both), 3) if both else None,
           "disagreements": [i for i in both if a[i] != b[i]]}
    (d / "agreement.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "eval/results/live_reserve/human_scoring")
