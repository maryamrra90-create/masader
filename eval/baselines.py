"""Simple baselines for the two AI components that have ground truth, so that their results can be read
against something trivial (validation deliverable, section 3). No model is called and nothing is tuned:
every baseline and its one setting are fixed in this file before it is run.

1. Duplicate and origin grouping (37-item synthetic corpus, ground truth `truth_group`):
     no_grouping      every item is its own group
     exact_copy       items are grouped only when their URL hash or their text hash is identical
     same_headline    items are grouped when the headline is the same after lower-casing and removing punctuation
   against the system (`processing.origin_groups.group` with the offline hashing embedder).

2. Output validator on seeded errors (set A: 20 hand-written wrong sentences and 10 correct ones; set B:
   every sentence of a brief on the synthetic corpus, mutated in up to 12 ways; the same sets as
   `eval/seeded_errors.py`):
     accept_all       no validator: nothing is blocked
     word_overlap     one rule: block a sentence when more than 30% of its content words are missing from the
                      cited evidence (the tolerance the simulator already uses; no check of figures,
                      negation, direction, attribution or citations)
     rules_only       the deterministic evidence rules alone (`rules.check_assertion`)
   against the system in simulated mode (rules + the lexical support check). The same comparison for the
   live system (rules + Claude Haiku) is read from the saved live files, where every blocked sentence
   records whether the rules or the model blocked it; no new model call is made.

Run: MODEL_MODE=simulated python eval/baselines.py      (needs PostgreSQL and Redis for set B)
Writes eval/results/baselines.json.
"""
from __future__ import annotations

import json
import re
from itertools import combinations

import quality
import seeded_errors
from common import RESULTS, save

from masader.rules import check_assertion
from masader.simulated.heuristics import content_words, support

OVERLAP_TOLERANCE = 0.30   # fixed before the run: the tolerance of the simulator's lexical check
VALIDATORS = ("accept_all", "word_overlap", "rules_only", "system_rules_plus_lexical_check")

LIVE_FILES = {   # saved live runs of the same seeded-error harness (rules + Claude Haiku)
    "ai-1.0, final test, seeded-only run 46239964442": "live_seeded_only/seeded_errors_live_seeded_only.json",
    "ai-1.1, held-out reserve, run 46256994852": "seeded_errors_live_reserve.json",
    "ai-1.2, first fresh set, run 46273754587": "ai-1.2_fresh/seeded_errors_live_fresh.json",
    "ai-1.3, second fresh set, run 46283886217": "ai-1.3_fresh2/seeded_errors_live_fresh2.json",
    "ai-1.3, release gate, validation set, run 46286401046": "ai-1.3_release_gate/seeded_errors_live_validation.json",
}


def prf(tp: int, fp: int, fn: int) -> dict:
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(tp / (tp + fp), 3) if tp + fp else None,
            "recall": round(tp / (tp + fn), 3) if tp + fn else 0.0}


def grouping() -> dict:
    from masader.connectors import fixture
    from masader.ids import url_hash
    from masader.processing.text import content_hash

    rows = fixture.load()
    truth = [r["truth_group"] for r in rows]

    def pairs(key_of) -> dict:
        keys = [key_of(i, r) for i, r in enumerate(rows)]
        tp = fp = fn = 0
        for a, b in combinations(range(len(rows)), 2):
            same_truth = truth[a] == truth[b]
            same_pred = bool(set(keys[a]) & set(keys[b]))
            tp += same_truth and same_pred
            fp += same_pred and not same_truth
            fn += same_truth and not same_pred
        return prf(tp, fp, fn)

    def headline(r: dict) -> str:
        return re.sub(r"[^\w\s]", "", r["title"].lower()).strip()

    system = quality.dedup()
    return {"items": len(rows), "true_groups": len(set(truth)),
            "true_pairs": sum(truth[a] == truth[b] for a, b in combinations(range(len(rows)), 2)),
            "no_grouping": pairs(lambda i, r: (f"item-{i}",)),
            "exact_copy": pairs(lambda i, r: (url_hash(r["url"]), content_hash(r["title"] + "\n" + r["body"]))),
            "same_headline": pairs(lambda i, r: (headline(r),)),
            "system_hashing_embedder": system["all_pairs"],
            "system_by_language_pair": system["by_language_pair"]}


def _recording_validate(a, claims, labels, evidence_of, attributed: bool = False) -> tuple[bool, str]:
    """Stands in for seeded_errors.validate: returns the system's verdict and records every baseline's verdict."""
    fails = check_assertion(a, claims, labels, attributed=attributed)
    evidence = evidence_of(a.cited)
    lexical = support({"assertions": [{"n": a.n, "text": a.text, "cites": a.cited, "evidence": evidence}]})["results"][0]
    words = content_words(a.text)
    missing = words - content_words(" ".join(evidence))
    flags = {"accept_all": False,
             "word_overlap": bool(words) and len(missing) / len(words) > OVERLAP_TOLERANCE,
             "rules_only": bool(fails),
             "system_rules_plus_lexical_check": bool(fails) or lexical["result"] == "fail"}
    return flags["system_rules_plus_lexical_check"], json.dumps(flags)


def _rates(caught: int, seeded: int, blocked: int, good: int) -> dict:
    return {"seeded_caught": caught, "seeded_total": seeded, "detection_rate": round(caught / seeded, 3),
            "detection_ci95_wilson": [max(0.0, x) for x in seeded_errors.wilson(caught, seeded)],
            "correct_blocked": blocked, "correct_total": good, "false_block_rate": round(blocked / good, 3)}


def validator_simulated() -> dict:
    original = seeded_errors.validate
    seeded_errors.validate = _recording_validate
    try:
        sets = {"set_a_handwritten": seeded_errors.set_a(), "set_b_generated": seeded_errors.set_b()}
    finally:
        seeded_errors.validate = original
    out = {}
    for name, s in sets.items():
        seeded = [json.loads(x["by"]) for x in s["seeded"]]
        good = [json.loads(x["by"]) for x in s["good"]]
        out[name] = {v: _rates(sum(f[v] for f in seeded), len(seeded), sum(f[v] for f in good), len(good)) for v in VALIDATORS}
    return out


def validator_live_saved() -> dict:
    """Rules alone against rules + Claude Haiku, read from saved live files (generated set B of each run)."""
    out = {}
    for label, rel in LIVE_FILES.items():
        s = json.loads((RESULTS / rel).read_text())["set_b_generated_from_pipeline_report"]
        seeded, good = s["seeded"], s["good"]
        by_rules_seeded = sum(x["caught"] and x["by"].startswith("rules") for x in seeded)
        by_rules_good = sum(x["blocked"] and x["by"].startswith("rules") for x in good)
        out[label] = {"file": f"eval/results/{rel}",
                      "accept_all": _rates(0, len(seeded), 0, len(good)),
                      "rules_only": _rates(by_rules_seeded, len(seeded), by_rules_good, len(good)),
                      "system_rules_plus_claude_haiku": _rates(sum(x["caught"] for x in seeded), len(seeded),
                                                               sum(x["blocked"] for x in good), len(good))}
    return out


def main() -> dict:
    from masader.settings import settings
    if settings.model_mode != "simulated":
        raise SystemExit("eval/baselines.py makes no model call: run it with MODEL_MODE=simulated")
    out = {"what": "simple baselines for duplicate grouping and for the output validator; no model call",
           "fixed_before_the_run": {"word_overlap_tolerance": OVERLAP_TOLERANCE,
                                    "note": "baselines and their settings are defined in eval/baselines.py and were not changed after the first run"},
           "duplicate_grouping": grouping(),
           "validator_simulated_mode": validator_simulated(),
           "validator_live_saved_runs": validator_live_saved()}
    save("baselines", out)
    for name, s in out["validator_simulated_mode"].items():
        print(name, {v: (r["seeded_caught"], r["seeded_total"], r["correct_blocked"], r["correct_total"]) for v, r in s.items()})
    print({k: v for k, v in out["duplicate_grouping"].items() if isinstance(v, dict) and "tp" in v})
    return out


if __name__ == "__main__":
    main()
