# Two-person scoring of the reserved-request briefs

Purpose: proposal criterion M5 asks for the support rate to be scored by people, not only by the automated
judge. Two people score **the same sentences independently (16 in the held-out run)**. Then the script compares them with each other
and with the judge.

**Files** (written by the reserved-request run, in `eval/results/live_reserve/human_scoring/`):
* `sheet_scorer_A.csv` and `sheet_scorer_B.csv`: one blank sheet per person, with the same sentences drawn at
  random (seed 20261129) from the delivered sentences of the 6 reserved requests.
* `evidence_pack.md`: for each sentence, the cited passages, the publisher, the publication date, the headline
  and the link.
* `judge_key_do_not_show_scorers.csv`: the judge's labels. **Do not open it or show it to the scorers until
  both sheets are done.**

**Who scores:** MRA and one other person (a classmate, a colleague, or the course TA). Neither sees the other's
sheet or the judge key until both are finished.

**How to score each sentence** (column "label"), using only the evidence pack, never outside knowledge:
* `supported`: every detail of the sentence is in the passage, the headline or the metadata. Details include
  the event, number, date, name, actor, place, title and who said it, and any hedge such as "reportedly".
  Naming the listed publisher ("according to BBC News") counts as supported. The publication date counts only
  when the sentence gives it as the date of the report ("reported on 27 November").
* `partly`: the core is there, but one detail is missing, added or stretched.
* `not supported`: the core is not in the evidence, or the evidence says something else.

Write one line of reason and the minutes spent per sentence. The 16 held-out sentences take about 20 to 30 minutes per person.

**When both are done:**

    python eval/score_agreement.py eval/results/live_reserve/human_scoring

The script writes `agreement.json`. It holds:
* each scorer's fully supported rate;
* the raw agreement between the two scorers and Cohen's kappa;
* each scorer's agreement with the judge;
* the item numbers of the disagreements.

Talk through each disagreement and write the final label in a third column if you want a consensus figure.
Send the two filled sheets to Claude and the report (M5) and slides will be updated with the human numbers
next to the judge's.

The ready-to-send pack is in `docs/human_checks/scoring_pack/`: one Excel sheet per reviewer (question asked, sentence, source text, separate dropdowns for factual support and for relevance) and a short message to send with it. Each reviewer works alone and the scores are left blank until they return.
