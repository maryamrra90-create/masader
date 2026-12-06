# Review round of 29 November 2026: results as measured

This page holds every number of the review round in one place. Historical results (release ai-1.0) and new
results (candidate ai-1.1) are kept apart, and so are real requests and synthetic cases. Nothing here has been
checked by a person yet: the judge is a model (Claude Opus 5.5), and the two-person scoring is still to do.

## 1. Corrections to the earlier report (historical, release ai-1.0)

| Item | Earlier wording | Correct reading | File |
|---|---|---|---|
| Fully supported sentences, 10 final-test requests | 125 of 166 = 75% | **103 of 138 = 74.6%** (Wilson 95% CI 0.67–0.81). The 125/166 also counted the synthetic Hormuz corpus brief, 22 of 28, which is not a real request | `eval/results/live_eval.json`, run 46238249970 |
| Seeded errors, main final-test run | not shown | 112 of 112 caught, but **19 of 28 correct sentences wrongly blocked** (the harness did not yet pass the sentence's attribution) | `eval/results/seeded_errors_live.json`, run 46238249970 |
| Seeded errors, later seeded-only run | 118/120 | 118 of 120 caught, **7 of 27 correct sentences wrongly blocked** | `eval/results/live_seeded_only/`, run 46239964442 |
| Tests and coverage | 153 tests, 93.5% | True for commit 7dedd5d (`tests_coverage.json`). The code returned now: 173 tests, 173 passed, 0 failed, 0 skipped, 93.5% line coverage, on PostgreSQL 16, Redis and real worker processes | `eval/results/tests_run_4f6c1e2.json` |
| Relevance (not measured before) | none | Judged afterwards on the same 138 sentences: **54 relevant to the question, 39.1%**; 40 both supported and relevant, 4.0 per brief | `baseline_relevance` in `eval/results/live_eval_reserve.json` |
| Spend | "cost" | Recorded spend: provider token counts times list prices. It has not been reconciled with the provider invoice | `spend` in every result file |

## 2. Why a tanker crash appeared in the Egypt and IMF brief (request EE09)

The live feeds held Egyptian news but nothing on the IMF programme. Retrieval matched the word "Egypt", the
extractor was asked for up to 8 claims per document and filled the slots, and no later stage asked whether a
claim answered the question. The validator checked each sentence against its own passage, which it matched, so
the sentence passed. Fix (D-31): the extractor must mark each claim `answers_question`, claims marked false
are dropped, and a rule drops claims whose passage and headline share no topic word with the request. A brief
with nothing relevant now says so instead of filling the page. Regression test:
`tests/unit/test_relevance.py::test_tanker_crash_is_off_topic_for_an_economy_brief`.

## 3. New results, candidate ai-1.1 (commit 4f6c1e2, branch `ai-1.1-candidate`)

Tuning used the development and validation sets only. The candidate was then frozen and the six reserved
requests of the 28 November freeze, never run before, were run once.

| Measure, real requests only | Development (4) | Validation (8) | **Held-out reserve (6), one run** |
|---|---|---|---|
| Run | 46254996508 | 46255925367 | **46256994852** |
| Briefs delivered | 4 | 7, and 1 held for review | 6 |
| Briefs with no finding | 1 | 3 | **3** |
| Cited sentences | 22 | 71 | **16** |
| Fully supported (judge v2) | 21 = 95.5% (Wilson 0.78–0.99) | 70 = 98.6% (0.92–1.00) | **16 = 100% (0.81–1.00)** |
| Same sentences, old judge v1 | 63.6% | 64.8% | 68.8% |
| Relevant to the question | 22 = 100% | 68 = 95.8% | **10 = 62.5% (0.39–0.82)** |
| Useful (supported and relevant) | 21 | 67 | **10** |
| Useful per brief, empty briefs counted | 5.25 | 8.38 | **1.67** |
| Invented citations | 0 | 0 | **0** |
| Removed by the validator | 3 | 16 | 1 |
| of which judged correct (wrongly blocked) | 1 | **14** | 1 |
| Recorded spend, whole run | US$0.435 | US$0.918 (both releases, whole gate) | US$0.388 |
| Calls costing more than their reservation | 0 | 0 | 0 |

Synthetic cases, reported separately:

| Synthetic case | Development | Validation | Reserve |
|---|---|---|---|
| Hormuz corpus brief, fully supported | 23 of 24 | 25 of 25 | 23 of 24 |
| Seeded errors caught, generated set | 150 of 150 | 156 of 156 | 140 of 140 |
| Correct sentences wrongly blocked, generated set | 3 of 24 | 1 of 25 | 3 of 24 |
| Seeded errors caught, hand-written set | 20 of 20 | 20 of 20 | 20 of 20 |
| Correct sentences wrongly blocked, hand-written set | 2 of 10 | 2 of 10 | 2 of 10 |

## 4. What the held-out result does and does not show

* **Accuracy:** no sentence in the six held-out briefs was judged unsupported or partly supported, and no
  citation was invented. With only 16 sentences the lower bound is 0.81, below the 0.85 the proposal asks
  for, so **target M5 is still not demonstrated**.
* **Relevance and volume got worse, not better, on unseen requests.** Three of six briefs were empty because
  the live sources held nothing on the topic that week (GDELT refused 4 of 6 calls with HTTP 429). The Red
  Sea shipping brief (SD01) carried three supported sentences about daily life in Riyadh, none relevant: neither
  the extractor's own mark nor the topic-word rule caught them. Useful sentences per brief fell from 4.0
  (first final test, other requests) to 1.67. The system is now more careful than it is useful.
* **Repetition:** some sentences repeat each other or describe the article ("the report was published on 23
  November"). The judge marks them supported; a reader gains nothing. They are counted as they are.
* **The two judges disagree.** Judge v2 sees the verified publisher, date and headline; judge v1 saw the
  passage only. On the same sentences v1 gives 64–69%. Which is right is a question for the two human
  scorers; the sheets are in `eval/results/live_reserve/human_scoring/`.

## 5. Release gate: not passed

`eval/release_gate.py`, run 46255925367, result in `eval/results/ai-1.1_release_gate/release_gate.json`.
Ten of twelve checks passed. Two failed:

1. **Change in quality against the current release, same judge (v1) on both: −15.5 points** (95% CI −34.6 to
   −4.9, 5 paired requests); the limit is −5. Part of this is the new sentences naming publisher and date,
   which judge v1 cannot see, but that explanation is not proven.
2. **Replay rehearsal:** 1 of 4 development briefs was held for review instead of delivered.

Also measured: 14 of 16 sentences the validator removed on validation requests were judged correct, mostly
through `actor_not_in_evidence` on outlet names and `disputed_without_other_version`. p95 report time 42.6 s
against 42.1 s; mean recorded cost per report US$0.081 against US$0.123; rollback rehearsal passed; 67
security tests passed. **Decision: ai-1.1 is not promoted.** The repository's current `config/active.yaml` holds the
unpromoted candidate so that the results can be reproduced; the published release v1.0.0 remains ai-1.0.

## 6. Checks that need a person (not done, left blank)

| Check | Who | Material | Result |
|---|---|---|---|
| Two people score the same 16 held-out sentences without seeing the judge | two reviewers | `docs/human_checks/human_scoring_protocol.md` | blank |
| A classmate starts the system from the README alone | one classmate | `docs/human_checks/readme_trial_form.md` | blank |
| Demo video | done differently | The student chose an AI-narrated video and had it remade on 29 Nov; `Masader_Demo.mp4` (7 min 8 s) includes a screen recording of the system with real Claude models and live feeds (Actions run 46286379475); see `docs/demo_v2/production_notes.md` | done, AI voice declared |
| Full stack on Docker | done | `python ops/verify_stack.py`; log in `eval/results/verify_stack.log` | 11 of 11 checks passed (simulated model mode) |
| Reconcile recorded spend with the provider invoice | student | Anthropic console, usage for 29 Nov | blank |
| Informal feedback (not an evaluation result) | two colleagues, relayed by the author | none: second-hand, no names, durations or specific questions recorded | they told the author informally that Masader saved them time preparing work reports and let them cover a wider range of topics |
| Declaration signature | student | `docs/declaration.md` | typed signature entered on the student's instruction, 29 Nov 2026 |

## 7. Found by CI on this branch

The first CI run on the pull request failed at the security step: bandit reported three medium findings
(B608, SQL text built with an f-string) in the queries that credit GDELT items to their publisher. The
embedded text is a module constant and no request data enters it, so the three lines are marked
`# nosec B608` with that reason in the code. The 173 tests of `tests_run_4f6c1e2.json` were run outside CI on
PostgreSQL, Redis and real workers; the CI test result for the final commit is on the pull request.

## 8. Validation appendix

The validation work (independent re-run of the 173 tests on a fresh machine, recount of 56 reported numbers,
verdict per requirement) is in `docs/validation/`. Its three reporting points were corrected in the
Implementation Report; `docs/validation/README.md` lists what changed after it was written.

## 9. After the review: candidate ai-1.2 (not measured live)

Changes made on 29 November after the reserve run, decision D-33 in `docs/deviations.md`:

| Change | Why | Evidence so far |
|---|---|---|
| The validator leaves out a final sentence that is true but not an answer (publication date only, a repeat, or `answers_question: false` from the support model, which now receives the request) | 6 of 16 reserve sentences were judged not relevant | Unit tests and one pipeline test on the simulated model. Replaying the two text-only filters on saved sentences: 11 of 96 validation sentences and 4 of 40 reserve sentences would be left out. |
| rules-1.5.0: outlet named in words matches its domain; a disputed assertion split from a two-version sentence is accepted | 14 of 16 sentences the validator removed in the validation run were judged correct | Unit tests. 8 of the 20 removed validation sentences failed only for these two causes. |
| GDELT retries wait 6, 12, 24 s; one second pass over refused queries | About half the GDELT queries returned HTTP 429 in every run | Unit test of the wait times. Not yet seen against the live service. |
| Release check requires every expected request exactly once with status delivered | The old check passed on an empty result list | 9 unit tests, including one missing result. The recorded decision for ai-1.1 is unchanged: 10 of 12 checks passed. |

What is not known: whether ai-1.2 raises relevance or keeps support at the level of the reserve run. No live
request has been run on it. All 28 frozen requests have been used at least once, so a fair test needs newly
drawn requests, run once, and scored by two people as well as the judge.

## 10. One live run of ai-1.2 on eight fresh requests (run 46273754587, 29 November)

The eight requests are in `eval/sets/fresh.csv`. They were written (not drawn at random from a pool, because all 28
drawn requests had been used) and frozen in the manifest before the run. The run was made once. All labels are the
automated judge's (Claude Opus 5.5); no person has scored these sentences.

| Measure | Result |
|---|---|
| Briefs delivered | 8 of 8, **5 of them with no finding** (each names the unanswered question under "Evidence gaps") |
| Cited sentences fully supported | 25 of 26 = 96.2% (bootstrap 95% interval 0.75 to 1.00) |
| Relevant to the question | 26 of 26 |
| Useful sentences per brief | 3.12 (19 of the 26 sentences come from one brief, FS01) |
| Invented citations | 0 |
| Sentences left out as not an answer | 8 (6 publication date only, 2 repeats); 1 more removed as unsupported, which the judge labels partly supported |
| Seeded errors caught | 160 of 160, 7.1% of correct sentences wrongly blocked |
| GDELT | 7 of 14 calls still refused after the longer waits and the second pass |
| Recorded spend | US$1.08 (pipeline and seeded test 0.66, judge 0.32, baseline relevance 0.11); not reconciled with the invoice |

What it shows: on these requests the sentences that reached a brief were on the question, and support stayed high.
What it does not show: the 90% target with a lower bound of 85% (26 sentences, three briefs, interval down to 0.75);
that briefs are usually non-empty (5 of 8 were empty: the feeds held little on those topics and GDELT refused half
the queries); or what human scorers would say. The release gate was not rerun, so ai-1.2 is still not promoted.
The empty briefs are the main open weakness: coverage of sources, not the checking, now limits usefulness.

## 11. Why five briefs were empty, and what was changed (candidate ai-1.3, not measured live)

One cause per empty brief, from what run 46273754587 recorded (`eval/results/ai-1.2_fresh/empty_briefs.json`):

| Request | Topic | Cause | Evidence |
|---|---|---|---|
| FE02 | Gulf stock markets and share listings | news search refused the request | GDELT returned HTTP 429 on both passes |
| FS04 | Security and politics in Somalia | news search refused the request | GDELT rejected the query: a dash in "al-Shabaab" must be quoted |
| FE03 | Solar and renewable power projects in the Gulf | no usable source | GDELT returned 13 items; no headline mentioned solar or renewable power; 0 claims |
| FE04 | Turkey's economy, inflation and central bank | no usable source | GDELT returned 158 items, mostly about Thanksgiving turkey prices; 0 claims |
| FS02 | Turkey's regional diplomacy | no usable source | GDELT returned 13 items of the same kind; 0 claims, 2 dropped as off the question |

Tally: no usable source 3, refused 2, findings removed by the validator 0. Requests with at least one supported
and relevant sentence: 3 of 8 (FE01, FS01, FS03).

The most common cause was fixed by widening the sources (decision D-34): 16 RSS feeds with summaries were added
after a free check that each answers and carries summaries, and dashed words in GDELT queries are now quoted
(with the quoted form GDELT returned 33 Somalia headlines in the check). This configuration is named ai-1.3. It
has unit tests only. Whether it produces fewer empty briefs is not known until it is run on the 8 new requests of
`eval/sets/fresh2.csv`. Blank scoring sheets for the 26 sentences of the first fresh run are in
`docs/human_checks/scoring_pack_fresh/`; no person has scored them.

The release check was also corrected: it reads the candidate's name and versions from `config/`, and it uses a
result file only if the evaluation exited 0 and wrote the file during this run. No release decision has been saved
for ai-1.2 or ai-1.3 yet; the last saved decision is ai-1.1, 10 of 12 checks, not promoted.

## 12. One live run of ai-1.3 on eight further new requests (run 46283886217, 29 November)

The requests are in `eval/sets/fresh2.csv`: written (not drawn) after the first fresh set was used, on topics
different from the ones that came back empty, and frozen before the run. One run. Labels are the automated
judge's (Claude Opus 5.5); no person has scored these sentences.

| Measure | ai-1.2, first fresh set | ai-1.3, second fresh set |
|---|---|---|
| Requests with at least one supported, relevant sentence | 3 of 8 | **7 of 8** |
| Empty briefs and their cause | 5 (3 no usable source, 2 refused) | 1 (GS03 Jordan: no usable source) |
| Brief status | 8 delivered | 6 delivered, **2 held for review** (GE01, GE04: more than 20% of sentences failed validation) |
| Cited sentences fully supported | 25 of 26 = 96.2% (0.75 to 1.00) | 102 of 107 = 95.3% (bootstrap 95% interval 0.929 to 0.982) |
| Relevant to the question | 26 of 26 | 103 of 107 = 96.3% |
| Useful sentences per brief | 3.12 | 12.25 |
| Invented citations | 0 | 0 |
| Removed by the validator | 9 | 58 (27 as not an answer: repeats, publication-only, off the question). The judge labels 46 of the 58 supported, so the validator still removes correct sentences |
| Seeded errors caught; correct sentences wrongly blocked | 160 of 160; 7.1% | all caught; **25%** wrongly blocked |
| Sources | 2 RSS feeds; GDELT refused 7 of 14 calls | 17 of 18 RSS feeds answered (Al-Monitor refused, HTTP 403); GDELT refused 4 of 11 calls |
| Recorded spend | US$1.08 | US$2.47 (pipeline and seeded test 1.54, judge 0.83, baseline relevance 0.11) |

What it shows: with wider sources most requests got an answer, and on this run the support rate and its lower
bound are above the 90% and 85% targets by the automated judge. What it does not show: a human-confirmed
result; a passed release gate (not run for ai-1.3, so it stays an unpromoted candidate); or stability across runs
(one run, and the two fresh sets have different topics, so the two columns are not a controlled comparison).
Open weaknesses seen in this run: two briefs were held for review, the validator wrongly blocked 25% of correct
sentences in the seeded test, and the cost per run rose with the number of sources.

## 13. Release gate for ai-1.3: not passed (run 46286401046, 29 November)

The corrected gate read the candidate from `config/` ("ai-1.3 (writer v1.2, extractor v1.2, support v1.2,
rules-1.5.0, judge v2)") and used only results written by this run. Saved in `eval/results/ai-1.3_release_gate/`.

**9 of 13 checks passed. Decision: ai-1.3 is not promoted; release v1.0.0 remains ai-1.0.**

| Check | Result |
|---|---|
| Both evaluations produced new results in this run | passed |
| Support rate at least 0.90 (judge v2, validation set) | **failed**: 52 of 58 = 0.897 |
| Lower 95% bound at least 0.85 | **failed**: 0.806 |
| Change from the current release above -5 points (paired, judge v1 on both) | **failed**: -19.9 points on six paired requests (interval -36.4 to +8.8) |
| Invented citations = 0 | passed |
| Seeded-error detection at least 95% | passed: 100%, 8.7% of correct sentences wrongly blocked |
| Reliability-rule tests | passed |
| p95 report time under 10 minutes | passed: 51.8 s |
| No more than 15% slower than the current release | **failed**: 51.8 s against 42.1 s (23% slower, more sources to read) |
| Mean cost per report no more than 20% above current | passed: US$0.102 against US$0.123 |
| Security tests | passed |
| Replay rehearsal delivered every expected request exactly once | passed: 4 of 4 development requests |
| Rollback rehearsal | passed |

On the validation set 5 of 8 briefs were delivered and 3 were held for review; 6 of 8 requests got at least one
supported, relevant sentence, and 1 brief was empty (no usable source). On the development set all 4 requests
were delivered and answered (36 of 39 sentences supported). Recorded spend for the gate: US$3.12.

Read together with section 12: the second fresh set gave 95.3% support, the validation set 89.7%. The honest
summary is "close to the target, not reliably above it", measured by an automated judge on small sets.

**Note added on 6 December 2026.** The support figures in sections 12 and 13 count every scored brief, including
the briefs that were held for review and not delivered. The proposal defines the rate on delivered briefs.
Counted on delivered briefs only from the same saved labels (`eval/delivered_only.py`), the second fresh set
gives 65 of 68 = 95.6% (in place of 102 of 107 = 95.3%) and the validation set 41 of 47 = 87.2% (in place of
52 of 58 = 89.7%). The reading and the gate decision do not change. Both counts are in
[`VALIDATION.md`](https://github.com/maryamrra90-create/masader/blob/main/VALIDATION.md), Section 3.4.
