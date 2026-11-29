# Oral defence practice: six points only you can earn

Do this aloud, twice, with a timer. Close the report. For each question speak for 45 to 60 seconds, then check
yourself against the "must say" list. Record the second round on your phone and listen once.

| # | Likely jury question | Must say (in your own words) | Open this if asked to show it |
|---|---|---|---|
| 1 | What does the system do, and what is real? | A request becomes a cited brief in eight stages. Live runs use Claude and real RSS, World Bank and GDELT. Repeatable tests use a simulator and a synthetic corpus, and every brief says which. | `README.md`, a brief in `eval/results/live_reserve/` |
| 2 | Why can a retried stage not commit twice? | Each stage takes a lease. The commit is one UPDATE that matches only `status='running'` and my lease owner. A worker that lost its lease matches zero rows, so its result is discarded. Drill: kill a worker mid-stage, the brief is delivered once. | `masader/pipeline/kit.py`, `eval/results/drills.json` |
| 3 | Your quality target is 90%. Did you meet it? | No. 103 of 138, 74.6%, on the final test. I earlier reported 125 of 166, which wrongly included a synthetic brief. On six held-out requests the candidate scored 16 of 16, but that is too few sentences, three briefs were empty, and a model judged it, not people. | `docs/review_round_results.md` |
| 4 | Tell us about one real failure. | The tanker crash in the Egypt and IMF brief. Retrieval matched "Egypt", the extractor filled its slots, nothing checked relevance, and the validator only compared the sentence with its own passage. Only 39% of sentences answered their question. Lesson: a supported sentence can still be useless, so I now measure useful sentences per brief. | `tests/unit/test_relevance.py` |
| 5 | Why did you not release your improvement? | The release gate failed two of twelve checks: quality against the current release fell 15.5 points with the same judge, and one replay brief was held for review. Also the validator removed 14 correct sentences of 16. A gate that I ignore is not a gate. | `eval/results/ai-1.1_release_gate/release_gate.json` |
| 6 | How did you use AI tools, and what is your own work? | Claude wrote most code and documents under my direction; ChatGPT reviewed the submission and its points led to the review round. I chose the problem, the requirements and the targets, decided what to accept, ran the checks, and I report the misses. Say plainly what you cannot yet explain line by line. | `docs/declaration.md` |

## Three follow-up questions to practise answering without notes

* "What is the difference between recorded spend and what the provider billed?" Recorded spend is token
  counts times list prices from my own table. I have not compared it with the invoice.
* "What would you do with two more weeks?" Human scoring, wider retrieval so briefs are not empty, loosen
  the two over-blocking rules, cloud host, then the gate again.
* "Why trust the judge?" I do not fully. Two versions of it disagree by about 30 points on the same
  sentences. That is why the two-person scoring sheets exist.

## Rule for the room

If you do not know, say "I have not measured that" and name the file where it would be measured. Do not
defend a number you cannot trace.
