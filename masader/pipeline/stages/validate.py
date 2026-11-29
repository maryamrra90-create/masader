"""Stage 7, validate: the output validator (architecture D.2 step 11, FR9, NFR quality).

1. the splitter turns the draft into numbered checkable assertions (what_to_watch is not checked);
2. rule checks (masader.rules.check_assertion): citation present, numbers / dates / speaker in the cited
   evidence, wording that matches the label (attribution, both versions, no forecast in findings);
3. the support check, on a model other than the writer's (NoIndependentModel -> human review);
4. failed assertions get one rewrite by the writer and are checked again; still failing -> removed;
5. more than 20% removed -> the report goes to review instead of delivery.

D-33 (answer the question): three kinds of sentence are true to their evidence and still do not belong in the brief.
They are removed with their own reason and are not sent for a rewrite, because wording cannot fix them:
  - `publication_only`: says only when a report was published;
  - `duplicate`: repeats a sentence already kept;
  - `off_question`: the support model, which also receives the request, says it does not help answer it.
These removals are counted apart (`assertions_off_question`): the 20% review limit is about sentences that failed
the evidence checks, and the render stage names every question the remaining sentences leave unanswered.
"""
from __future__ import annotations

from ... import config
from ...gateway.client import base_model
from ...processing.relevance import near_duplicate, publication_only
from ...rules import Assertion, check_assertion
from ...rules.evidence_rules import ATTRIB
from ..kit import Ctx, StageResult, run_calls
from .brief import labelled_claims, rule_inputs
from .write import WRITER_FIELDS

CHECKED = ("key_findings", "by_the_numbers", "disputed", "actors", "analysis")
NOT_AN_ANSWER = ("publication_only", "duplicate", "off_question")


def not_an_answer(reasons: list[str]) -> bool:
    return bool(reasons) and reasons[0].split(":")[0] in NOT_AN_ANSWER


def _request(ctx: Ctx) -> dict:
    return {k: ctx.request[k] for k in ("topic", "questions", "from", "to") if k in ctx.request}


def _evidence(cites: list[int], by_id: dict[int, dict]) -> list[str]:
    out = []
    for i in cites:
        if i in by_id:
            out.append(by_id[i]["text"])
            out += by_id[i]["passages"]
            meta = [f"publisher: {o}" for o in by_id[i].get("outlets") or ([by_id[i]["outlet"]] if by_id[i].get("outlet") else [])]
            meta += [f"published: {d}" for d in by_id[i].get("published") or []]
            meta += [f"headline: {h}" for h in by_id[i].get("headlines") or []]
            if meta:                                   # verified metadata, kept apart from the passage text (D-29)
                out.append("[metadata] " + "; ".join(meta))
    return out


def _attributed(a: dict, sentences: dict) -> bool:
    """The brief sentence this assertion was split from (same section, a shared citation) carries an attribution."""
    return any(set(a["cites"]) & set(s.get("cites") or []) and ATTRIB.search(s.get("text") or "")
               for s in sentences.get(a["section"], []))


def _paired(a: dict, sentences: dict) -> bool:
    """The brief sentence this assertion was split from cites two or more claims, so both versions are published."""
    return any(set(a["cites"]) & set(s.get("cites") or []) and len(set(s.get("cites") or [])) >= 2
               for s in sentences.get(a["section"], []))


def _check(ctx: Ctx, assertions: list[dict], by_id, cmap, lmap, exclude, sentences: dict | None = None,
           kept: list[str] | None = None) -> dict[int, list[str]]:
    """Not-an-answer filters, rule check, then support check for those that pass. Returns {n: fail reasons}.

    `kept`: sentences already accepted, for the duplicate filter (the rewrite pass gives the first pass's)."""
    fails = {}
    seen = list(kept or [])
    for a in assertions:
        if publication_only(a["text"]):
            fails[a["n"]] = ["publication_only"]
            continue
        if near_duplicate(a["text"], seen):
            fails[a["n"]] = ["duplicate"]
            continue
        seen.append(a["text"])
        cites = [int(x) for x in a["cites"] if isinstance(x, int)]
        fails[a["n"]] = check_assertion(Assertion(a["n"], a["section"], a["text"], cites, a.get("speaker")), cmap, lmap,
                                        attributed=bool(sentences) and _attributed(a, sentences),
                                        paired=bool(sentences) and _paired(a, sentences))
    to_support = [a for a in assertions if not fails[a["n"]]]
    if to_support:
        payload = {"request": _request(ctx),
                   "assertions": [{"n": a["n"], "text": a["text"], "cites": a["cites"],
                                   "evidence": _evidence(a["cites"], by_id)} for a in to_support]}
        res = run_calls(ctx, "support", [payload], exclude=exclude)[0]
        answered = {r["n"]: r for r in res.output["results"]}
        for a in to_support:
            r = answered.get(a["n"])
            if r is None:
                fails[a["n"]] = ["support_check_missing"]
            elif r.get("answers_question") is False:
                fails[a["n"]] = ["off_question: the support model says this does not help answer the request"]
            elif r["result"] == "fail":
                fails[a["n"]] = [f"unsupported: {r['reason']}"]
    return fails


def run(ctx: Ctx) -> StageResult:
    draft = ctx.output("write")
    sections = draft.get("sections") or {}
    claims = labelled_claims(ctx.report_id, ctx.output("label"))
    by_id = {c["id"]: c for c in claims}
    cmap, lmap = rule_inputs(claims)
    usable_ids = {c["id"] for c in claims if c["label"] != "insufficient"}
    watch = [s for s in sections.get("what_to_watch", []) if s["cites"] and set(s["cites"]) <= usable_ids]
    if not any(sections.get(k) for k in CHECKED):
        return StageResult({"sections": {"what_to_watch": watch}, "assertions": [], "removed_share": 0.0})
    exclude = (base_model(draft.get("writer_model")),) if draft.get("writer_model") else ()
    assertions = run_calls(ctx, "splitter", [{"sections": {k: sections.get(k, []) for k in CHECKED}}])[0].output["assertions"]
    fails = _check(ctx, assertions, by_id, cmap, lmap, exclude, sections)
    final = {a["n"]: dict(a, result="pass", fail_reason=None) for a in assertions if not fails[a["n"]]}
    for a in assertions:                               # D-33: no rewrite for a sentence that is not an answer
        if not_an_answer(fails[a["n"]]):
            final[a["n"]] = dict(a, result="removed", fail_reason="; ".join(fails[a["n"]])[:500])
    failing = [a for a in assertions if fails[a["n"]] and not not_an_answer(fails[a["n"]])]
    if failing:
        payload = {"request": _request(ctx), "claims": [{k: c[k] for k in WRITER_FIELDS} for c in claims if c["label"] != "insufficient"],
                   "rewrite": [{"n": a["n"], "section": a["section"], "text": a["text"], "cites": a["cites"],
                                "reasons": fails[a["n"]]} for a in failing]}
        rewritten = run_calls(ctx, "writer", [payload])[0].output["sections"]
        candidates = []
        for section in CHECKED:                        # match rewritten sentences to the failing ones, in order
            olds = [a for a in failing if a["section"] == section]
            for old, new in zip(olds, rewritten.get(section, []), strict=False):
                candidates.append({"n": old["n"], "section": section, "text": new["text"], "cites": new["cites"],
                                   "speaker": old.get("speaker"), "old": old})
        refails = _check(ctx, candidates, by_id, cmap, lmap, exclude,
                         kept=[a["text"] for a in final.values() if a["result"] == "pass"]) if candidates else {}
        redone = {c["n"]: c for c in candidates}
        for a in failing:
            c = redone.get(a["n"])
            if c is not None and not refails.get(a["n"]):
                final[a["n"]] = {"n": a["n"], "section": a["section"], "text": c["text"], "cites": c["cites"],
                                 "speaker": c.get("speaker"), "result": "rewritten", "fail_reason": "; ".join(fails[a["n"]])}
            else:
                why = fails[a["n"]] + (refails.get(a["n"], []) if c is not None else ["no rewrite returned"])
                final[a["n"]] = dict(a, result="removed", fail_reason="; ".join(why)[:500])
    off_question = sum(1 for a in final.values() if a["result"] == "removed" and not_an_answer([a["fail_reason"] or ""]))
    removed = sum(1 for a in final.values() if a["result"] == "removed") - off_question
    checked = len(final) - off_question                # the review limit is about sentences that failed the evidence checks
    share = removed / checked if checked else 0.0
    limit = config.thresholds()["validation"]["review_if_removed_share_over"]
    out_sections: dict[str, list] = {k: [] for k in CHECKED}
    for n in sorted(final):
        a = final[n]
        if a["result"] != "removed":
            out_sections.setdefault(a["section"], []).append({"text": a["text"], "cites": a["cites"]})
    out_sections["what_to_watch"] = watch
    ctx.stats.update({"assertions": len(final), "assertions_rewritten": sum(1 for a in final.values() if a["result"] == "rewritten"),
                      "assertions_removed": removed, "assertions_off_question": off_question})
    review = f"{removed} of {checked} assertions ({share:.0%}) failed validation, more than {limit:.0%}" if share > limit else None

    def write(c):
        c.execute("DELETE FROM report_assertions WHERE report_id=%s", (ctx.report_id,))
        for a in final.values():
            c.execute("INSERT INTO report_assertions (report_id, assertion_no, section, text, cited_claim_ids, result, fail_reason) "
                      "VALUES (%s,%s,%s,%s,%s,%s,%s)", (ctx.report_id, a["n"], a["section"], a["text"],
                                                       [int(x) for x in a["cites"]], a["result"], a["fail_reason"]))
    return StageResult({"sections": out_sections, "removed_share": round(share, 4), "review_reason": review}, write)
