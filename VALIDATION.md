# Masader: Validation Deliverable

**Project:** Masader, evidence-labelled research briefs (individual project) · **Student:** Mariam Alshamsi (26021253) ·
**Course:** MAAI7102 Software Engineering and Programming · **Date:** 6 December 2026 ·
**Product commit validated:** `8110922` (`main`); the exact checkout that holds this file and its evidence is
pinned in Section 6.2

**Repository:** <https://github.com/maryamrra90-create/masader> (public). Every link in this file is a full
GitHub address on the `main` branch, so the links open from any copy of this file: on GitHub, in the copy
uploaded on the LMS, or in a PDF made from it.

This file is the full validation record of the implemented system. It shows, with evidence that can be
re-run, which requirements the system meets, which it does not meet, and why. It links to test code,
scripts and raw result files and does not paste them. No feature was added for this deliverable; the only
new code is evaluation code ([eval/baselines.py], [perf/step_load.py], [perf/sample_resources.py],
[eval/validation_check.py] and [eval/delivered_only.py]).

**Revised on 6 December 2026** after a review of the first version. Three things changed: the support
figures are now given for delivered briefs only, next to the earlier figures that also counted briefs held for
review (Sections 3.3 to 3.7); Section 6 pins the exact checkout and states where Docker is needed; and FR15,
FR16, FR17 and NFR7 each have their own criterion in the proposal's words (Section 1.2). No status in the
matrix changed.

**How to read the evidence.** Every result in this file is marked as one of three kinds.

| Mark | Meaning | Where the raw files are |
|---|---|---|
| **6 Dec** | Measured again for this deliverable on 6 December 2026, on a clean checkout of commit `8110922` (Section 6 gives the commands and the machine) | [eval/results/validation_2026-12-06/][V] |
| **saved** | Measured earlier and kept as a raw file that records its own commit, date and machine. Not repeated on 6 Dec because it needs Docker or paid model calls | [eval/results/][R] |
| **estimate** | Not measured. Stated only in Section 5.3 | none |

**Result in one paragraph.** Masader works as an engineering system and does not yet meet its own AI quality
target. All 205 automated tests pass with 93.5% line coverage, the read API answers in 11 ms at the 95th
percentile with 50 users, six failure drills end in a delivered brief or a clear refusal, and the security
scans are clean. The proposal's main AI target, at least 90% of cited sentences fully supported with a lower
bound of 85%, is **not met** by the published release (74.6%) and is **not reliably met** by any candidate:
two candidates were taken through the release gate and both failed it, so neither was promoted. The output
validator catches seeded errors (98.3% with the real model) but also removes correct sentences (7 of 27).
Four planned human checks were not done and their results are left blank.

| | Pass | Partial | Fail |
|---|---|---|---|
| Functional requirements FR1 to FR17 | 10 | 2 | 5 (not built, all "Should" or "Could") |
| Non-functional requirements NFR1 to NFR12 | 5 | 4 | 3 |
| Proposal success criteria M1 to M10 | 5 | 4 | 1 (M5, AI quality) |

---

## 1. Acceptance criteria and traceability matrix

### 1.1 Where the thresholds come from, and when they were set

All thresholds were written before any implementation code or test existed:

* the **Project Proposal of 19 October 2026**: requirements FR1 to FR17 and NFR1 to NFR9 (Section 5) and
  the ten mandatory success criteria M1 to M10 (Section 13);
* the **Technical Architecture Deliverable v1.2 of 28 October 2026**, table A.4, which made the
  non-functional targets measurable, added NFR10 to NFR12, and revised NFR2 after a design experiment
  (report time is measured from admission to delivery, with at most 6 reports in progress).

Implementation began after both documents: the first commit in this repository is dated 18 November 2026.
The differences between the design and the build are listed in [docs/deviations.md] (D-01 to D-34).

**Thresholds, measures and instruments that changed after results were seen.** Each one is listed here
with its reason, as the brief asks. No numeric target was lowered.

| # | What changed after seeing results | Why | Effect on the verdict |
|---|---|---|---|
| 1 | **The judge prompt.** Judge v1 saw only the cited passage. Judge v2 (29 Nov) also sees the verified publisher, date and headline | Sentences that correctly name the outlet or date were marked "partly supported" by v1, because that information is in the source metadata and not in the passage | v2 gives higher scores (16 of 16 against 11 of 16 on the same sentences). **Both are reported side by side.** The release is judged with v1 only, comparisons between release and candidate use v1 on both, and the gap between the judges is treated as unresolved until people score the sentences |
| 2 | **Two measures were added:** relevance to the question, and useful sentences per brief (29 Nov) | A brief on Egypt and the IMF contained a supported sentence about a tanker crash: support alone did not show that a brief answers the question | Reported as measurements. They have **no pass threshold**, because none was set before testing |
| 3 | **The final test set was run twice.** The proposal says it is used once | Run 1 delivered 1 of 10 briefs because of three pipeline bugs ([docs/deviations.md], D-28). They were fixed and the set was run again | The 74.6% comes from the second run, so it is not a clean one-shot result. Run 1 is kept in [eval/results/live_test_run1/][R-run1]. Later sets (reserve, fresh, fresh2) were each run once |
| 4 | **Clarification cases re-tested.** First run 5 of 8, then 8 of 8 | The planner counted generic words as evidence (fix D-26) | The 8 of 8 is a re-test on the same eight cases, not an independent measurement |
| 5 | **Forecast-wording rule fixed after a seeded-error run** (rules-1.2.0) | A forecast added to an attributed sentence passed the rule (2 of 10 caught, then 10 of 10) | The simulated seeded-error figure is a re-test. The live figure uses a brief the model wrote afresh |
| 6 | **Release-gate delivery check made stricter** | The old check passed when the result list was empty | Stricter, not looser: every expected request must appear exactly once with status delivered |
| 7 | **Duplicate grouping has no numeric target in the proposal.** The regression test fixes "no two different stories joined, every same-language copy found" | The floor was written after the first measurement so that later changes cannot make grouping worse | It is a regression floor, not a target set in advance. FR5 is rated on the requirement text |
| 8 | **Automated judge in place of people.** The proposal says the student scores every sentence, a second reviewer scores 25%, and label agreement is at least 85% | The human scoring was not done | Not a threshold change. The human part of M5 is **unmeasured** and M5 is rated fail |
| 9 | **Smaller evaluation sets** than the 30 requests the proposal planned: 28 candidates, final test 10, reserve 6 | Time, and all drawn requests were used | Intervals are wide. Stated with every result |
| 10 | **The support rate is now also counted on delivered briefs only** (recount of 6 Dec from the saved judge labels, after a review of the first version of this file) | M5 defines the rate on delivered briefs, but the run summaries also counted the sentences of briefs that were held for review | Second fresh set: 65 of 68 = 95.6% delivered only, 102 of 107 = 95.3% all scored. Validation set: 41 of 47 = 87.2% delivered only, 52 of 58 = 89.7% all scored. Both counts are shown wherever they differ. No status changes |

### 1.2 Traceability matrix

In the "Test(s)" column, test names are functions in the linked test file. Unless a cell says "saved", the
test or script was run on 6 Dec and passed in that run ([tests_run_8110922.json][V-tests]).

**Functional requirements** (Proposal, Section 5)

FR12 and FR14 to FR17 are the proposal's "Should" and "Could" items for stage 2. The proposal gives their
thresholds as conditional criteria C1 to C9, "assessed only if the feature is implemented" (Section 13). None
of the five was implemented, so each row below quotes the proposal's requirement and threshold, says where the
proposal set no threshold, and is rated fail (not built). "Planned" test codes are those of the proposal's
test plan.

| Requirement | Acceptance criterion | Test(s) | Result | Status (pass / fail / partial) |
|---|---|---|---|---|
| **FR1** Submit a one-off request with an API key | A valid request gets `202` and a report id; no key or a wrong key gets `401`; a malformed body gets `400`; a repeated `Idempotency-Key` returns the same report | [test_api.py]: `test_auth`, `test_validation_errors`, `test_idempotency`. [test_http_worker_flow.py]: `test_request_to_published_report_over_http` | All pass, 6 Dec | pass |
| **FR2** Detect broad, ambiguous, unsupported or low-evidence requests; ask at most 3 questions | The expected questions are returned for each of 8 prepared cases, never more than 3; the planner falls back to rules if its model fails | [test_api.py]: `test_planner_rules`, `test_clarification_flow_and_answer_validation`, `test_too_little_evidence_offers_to_widen`, `test_planner_model_failure_falls_back_to_rules`. [eval/quality.py] | 8 of 8 cases, 6 Dec ([quality.json][V-quality]). First run was 5 of 8 (Section 1.1, row 4) | pass (re-test) |
| **FR3** Collect from GDELT, RSS feeds and the World Bank, on demand and on a schedule, under the source register | Each connector parses recorded responses and refuses unsafe XML; a source not in the register is skipped; a live run stores items from all three sources | [test_connectors_settings_render.py] (10 tests). [test_ingest_cli.py]: `test_a_later_copy_joins_the_stored_group_and_unregistered_sources_are_skipped`. Live runs, saved | Connector tests pass, 6 Dec. Live, saved: World Bank and 17 of 18 RSS feeds answered; **GDELT refused 4 of 11 calls** (HTTP 429) in the last run and between a third and two thirds of calls in the earlier runs ([live_eval_fresh2.json][R-fresh2]). Scheduled collection exists but is off by default and was not run over days | partial |
| **FR4** Four data tiers with provenance | Every finding of a delivered brief joins to claim, passage, item and source | [test_ingest_cli.py]: `test_seeded_corpus_is_grouped`. [test_pipeline.py]: `test_full_pipeline_delivers_a_labelled_brief`. [ops/verify_stack.py], saved | Pass, 6 Dec. Docker stack check "every finding carries a cited passage" passed, saved ([verify_stack.json][R-verify]) | pass |
| **FR5** Remove exact and near duplicates; group syndicated copies into one origin group | On the 37-item labelled corpus (26 true groups): no two different stories are joined and every copy of a story is found | [test_dedup_corpus.py] (4 tests). [test_eval_regression.py]: `test_grouping_never_joins_different_stories_and_finds_all_same_language_copies`. [eval/quality.py], [eval/baselines.py] | Precision 1.00. Recall 1.00 for same-language pairs (12 of 12) but **0.20 for Arabic and English pairs (2 of 10)**; overall recall 0.636, 6 Dec ([quality.json][V-quality]) | partial |
| **FR6** Extract claims with type, supporting passage and source | Every stored claim has a type and a passage that is found word for word in its source; a claim whose passage is not in the source is dropped | [test_simulator_and_schemas.py]: `test_extractor_copies_passages_verbatim_and_skips_injection_and_headlines`. [test_pipeline.py]: `test_full_pipeline_delivers_a_labelled_brief` | Pass, 6 Dec. Live, saved: 81 extractor calls all returned valid output, 0 invented passages ([live_eval.json][R-live]); in a later run 1 claim was dropped because its passage was not in the source | pass |
| **FR7** Evidence label for each claim: corroborated, single-source, disputed or insufficient, with a reason | All 20 constructed rule cases (test A15 of the proposal) get the expected label; M6 asks 100% | [test_rules_a15.py] (55 tests). [test_eval_regression.py]: `test_evidence_rules_label_all_a15_cases_correctly` | 20 of 20, 6 Dec ([quality.json][V-quality]) | pass |
| **FR8** One-page English brief; findings kept apart from analysis | A delivered brief has the labelled sections; analysis is not written as fact; source text is escaped in the HTML page | [test_simulator_and_schemas.py]: `test_writer_follows_the_label_rules`. [test_connectors_settings_render.py]: `test_html_render_escapes_source_text`. [test_pipeline.py]: `test_full_pipeline_delivers_a_labelled_brief` | Pass, 6 Dec. Live, saved: 10 of 10 final-test briefs delivered (release ai-1.0). Whether the content is good enough is M5 below | pass |
| **FR9** Validate every checkable assertion against the cited evidence; remove or flag unsupported ones | At least 95% of seeded wrong sentences are blocked (M6). A brief with more than 20% failed sentences is held for review | [test_rules_a15.py]. [test_pipeline.py]: `test_validator_independence_sends_report_to_review`, `test_sentence_that_does_not_answer_the_request_is_left_out`. [eval/seeded_errors.py]. Live, saved | Real model, saved: **118 of 120 = 98.3%** (95% interval 0.941 to 0.995), but **7 of 27 correct sentences were also blocked** ([seeded-only run][R-seeded]). Simulated check, 6 Dec: 107 of 111 = 96.4%, 0 of 16 blocked ([seeded_errors.json][V-seeded]). No threshold was set for wrongly blocked sentences | pass (with a measured side effect, Section 3.4) |
| **FR10** Private delivery; publication only after a reviewer approves; corrections as new versions | A brief is private until a reviewer publishes it; a published brief cannot be changed; a correction creates version 2 | [test_api.py]: `test_publish_withdraw_and_public_page`, `test_published_report_is_immutable`, `test_correction_creates_a_new_version`, `test_review_decision_for_in_review_report` | All pass, 6 Dec | pass |
| **FR11** JSON and a simple HTML page | Both formats are returned with an ETag; an unchanged report returns `304` | [test_api.py]: `test_report_access_etag_exports_and_cache` | Pass, 6 Dec | pass |
| **FR12** Watched topics refreshed on a schedule (Should) | Proposal: "refresh on schedule and create a new report version only when there is a material change, with a change note". Threshold (C5): "At least 95% of scheduled refreshes succeed; a new version only on material change, with a change note" | none (planned: I11, S6) | Not built (planned for stage 2). C5 not assessed | fail (not built) |
| **FR13** Label AI content; record model, prompt and configuration versions with each output | Each brief carries the AI label and the versions; simulated output is marked `sim:` and shows a banner | [test_pipeline.py]: `test_full_pipeline_delivers_a_labelled_brief`. [test_simulator_and_schemas.py]: `test_prompt_files_match_code` | Pass, 6 Dec | pass |
| **FR14** Statement-type classifier (Should) | Proposal: "Statement-type classifier serving the extractor and validator (LLM classification is used until it exists)". Threshold (C4): "Macro-F1 at least 0.80 on its test split; fallback rate to the LLM reported" | none (planned: A10, I9) | Not built. The extractor model assigns the type, as the requirement allows until the classifier exists. C4 not assessed | fail (not built) |
| **FR15** RSI module (Could) | Proposal: "Optional RSI module: compute a daily RSI and six sub-scores for configured country pairs, each linked to its evidence". Observable check: for each configured country pair and each day, one RSI value and six sub-scores are stored, and each sub-score opens the evidence it was computed from. Threshold (C8): "Direction agrees with expert judgement on at least 70% of 20 events; low-data flags shown" | none (planned: U1 RSI rules, A8 backtest on the 20 events, S2 drill-down to evidence) | Not built: the repository has no RSI code, no RSI method file and no backtest events. C8 not assessed | fail (not built) |
| **FR16** Web app with Arabic output, login and PDF (Should) | Proposal: "Web app with request, report, review and library pages, Arabic output with right-to-left layout, email login with four roles, and A4 PDF export". Observable checks: (1) the four pages exist and the main workflow passes on them in a browser test; (2) a brief requested in Arabic is written in Arabic and shown right to left; (3) a user signs in by email, and each of the four roles can do only what its role allows; (4) a brief downloads as an A4 PDF. Thresholds: C1, "Request, report, review and library pages with Arabic right-to-left layout; p95 page load under 2 s; Arabic-output requests evaluated as their own stratum, reported with intervals"; C7 for the PDF, "Pass the same end-to-end and quality checks as the one-page brief". **The proposal sets no threshold for email login and the four roles** | none (planned: U7 frontend components, S1 repeated in the browser with login and PDF download) | Not built (stage 2 by design, D-19). What exists in its place: one minimal English HTML form at `/`, API keys with three roles and no login (NFR4), a plain HTML page per brief (FR11), English output only, no PDF. C1 and C7 not assessed | fail (not built) |
| **FR17** Second topic area (Should) | Proposal: "A second topic area (technology monitoring) with the Guardian and arXiv connectors". Observable check: a Guardian connector and an arXiv connector parse recorded responses and store items under the source register, and a technology request ends in a delivered brief. Threshold (C2): "Its own sets drawn and frozen by the same procedure; the same quality criteria as M5", that is at least 90% of cited sentences fully supported with a lower 95% bound of at least 85% and 0 invented citations, on a frozen technology test set | none (planned: U3 connectors, S1) | Not built (D-19): [masader/connectors/] holds only the GDELT, RSS and World Bank connectors; the Guardian appears only as two RSS feeds of the first topic area in [config/sources.yaml]; there is no arXiv connector and no technology request set. C2 not assessed | fail (not built) |

**Non-functional requirements** (Proposal, Section 5; targets as made measurable in Architecture v1.2, table A.4)

| Requirement | Acceptance criterion | Test(s) | Result | Status (pass / fail / partial) |
|---|---|---|---|---|
| **NFR1** Read latency | `GET` report and status: p95 under 2 s with 50 concurrent users | [perf/run_load.py] with [perf/locustfile.py] | p95 **11 ms**, p99 24 ms, 4,439 requests, 0 failures, 6 Dec ([load_nfr1.json][V-load]). Load generator on the same machine as the API, not a deployed server | pass (local machine) |
| **NFR2** Report time, as revised in the architecture before the build | With at most 6 reports in progress, from admission to delivery: (a) p95 under 10 min for reports that need no recovery; (b) p95 under 15 min over all delivered reports; (c) fewer than 5% need recovery, over 7 days | [eval/report_time.py]. [test_api.py]: `test_admission_limit`. Live runs, saved | (a) Real models, saved: 10 reports took 11.6 to 51.1 s, one at a time ([live_eval.json][R-live]). Burst of 10 with simulated full-budget latency, 6 Dec: all 10 delivered, 333 to 381 s each from admission. 4 of the 10 were first refused with `429` and waited about 6 minutes to be admitted, so measured from first submission the slowest took 745 s ([report_time.json][V-burst]). The proposal's first wording (10 at once, under 10 minutes) is therefore **missed**; the architecture replaced it before the build. (b) and (c) need a 7-day run and were **not measured** | partial |
| **NFR3** Availability | At least 99% over 30 days while deployed; at least 98% of requests not 5xx | none | Not measured: the system was never deployed to a host (D-15) | fail (not measured) |
| **NFR4** Access control | Every `/v1` route needs a valid key; roles are enforced | [test_api.py]: `test_auth`, `test_eval_purpose_needs_admin`, `test_key_management`. [test_openapi_contract.py]: `test_every_v1_route_needs_an_api_key_except_public_pages` | All pass, 6 Dec | pass |
| **NFR5** Privacy | Personal data is redacted before any external AI call; no secrets in Git | [test_text_and_redact.py]: `test_redaction_of_personal_data`, `test_card_number_needs_luhn`, `test_input_policy`. [test_api.py]: `test_input_policy_and_redaction`. gitleaks in CI | Pass, 6 Dec. gitleaks scan of the whole history passed in [CI run 46302332706][CI] on this commit | pass |
| **NFR6** Cost | AI spend at most US$200 for the semester; a per-purpose cap is never exceeded | [test_gateway.py]: `test_budget_cap_refuses_the_call_before_it_is_made`, `test_concurrent_reservations_never_overspend`. [test_api.py]: `test_budget_admission`, `test_rate_limit` | Tests pass, 6 Dec. Recorded spend of all 13 saved live runs: **US$17.15** (pipeline 12.07, judge 4.23, relevance labels 0.85). Not compared with the provider invoice | pass (on recorded spend) |
| **NFR7** Arabic layout and accessibility of the web app | Proposal: "Once the web app exists: Arabic right-to-left layout and basic WCAG 2.1 AA accessibility (contrast, keyboard use)". Observable checks: (1) pages with Arabic content are marked and drawn right to left; (2) text contrast meets WCAG 2.1 level AA, which itself requires at least 4.5:1 for normal text (success criterion 1.4.3); (3) every function can be reached and used with the keyboard alone (success criterion 2.1.1). **The proposal sets no number of its own** beyond naming WCAG 2.1 AA, and architecture table A.4 does not restate NFR7. Related threshold: p95 page load under 2 s (NFR1: "the same target applies to web pages once they exist"; C1) | none (planned: U7, S1) | Not tested: the web app was not built, so the condition "once the web app exists" is not met. The existing HTML form and brief page are English, left to right, and were not checked against WCAG | fail (not built) |
| **NFR8** Reproducibility | Clean checkout to running stack in under 30 minutes, checked by a classmate | [ops/verify_stack.py], saved. Section 6 of this file | Docker stack: image built in 38 s, ready 11 s after `up`, full check 51 s, saved ([compose_stack.json][R-compose], [verify_stack.json][R-verify]). 6 Dec, without Docker: a new virtual environment installed in 24 s (packages already in pip's cache) and all tests ran in 2 minutes, by the author's AI assistant. **Classmate trial: blank (not done)** | partial |
| **NFR9** Retention | Full text removed after 30 days, AI traces after 90 days; a user's data is deleted on request | [test_ingest_cli.py]: `test_retention_purges_old_full_text_and_traces_but_keeps_excerpts`. [test_api.py]: `test_delete_user_data` | Pass, 6 Dec. Tested by moving dates in the database, not by waiting 30 days | pass |
| **NFR10** Memory | Sum of container limits at most 6.2 GiB on the 8 GiB host | `docker stats`, saved. [perf/sample_resources.py] | Idle Docker stack: 770 MiB in total, saved ([compose_stack.json][R-compose]). Under the burst, 6 Dec, without containers: peak 2408 MiB summed over all processes ([resource_summary.json][V-res]). Container limits are not set in `compose.yaml` | partial |
| **NFR11** Data volume | 255,500 stored items; search p95 under 500 ms without an index | none on the built system | Not tested on the built system. The corpus has 37 items. The figure in the architecture came from a design experiment | fail (not tested) |
| **NFR12** Recovery | RPO 24 h, RTO 4 h, rollback under 10 minutes | [ops/backup.sh], [ops/restore.sh]. Rollback rehearsal in [eval/release_gate.py] | Restore drill, saved: backup 0.45 s, restore 0.41 s, identical row counts and checksums, on a small database on the same machine ([restore_drill.json][R-restore]). Rollback rehearsal passed in both gate runs. Daily backups were not run and a restore onto a new host was not tried | partial |

**Proposal success criteria** (Proposal, Section 13; all ten are mandatory)

| Requirement | Acceptance criterion | Test(s) | Result | Status (pass / fail / partial) |
|---|---|---|---|---|
| **M1** Main workflow | Request, clarification, report in JSON and HTML, private delivery, reviewer approval and publication pass end-to-end tests **against the deployed API** | [test_http_worker_flow.py]: `test_request_to_published_report_over_http`. [ops/verify_stack.py], saved | Passes over real server and worker processes, 6 Dec, and on the local Docker stack, 11 of 11 checks, saved. **Not run against a cloud deployment** | partial |
| **M2** Functional requirements | All must-have requirements (FR1 to FR11, FR13) implemented and demonstrated | The FR rows above | 12 of 12 implemented. 10 pass in full; FR3 and FR5 have a measured gap | partial |
| **M3** Automated tests | 100% of critical and at least 95% of all tests pass; backend coverage at least 80% | [eval/test_record.py] | **205 of 205 pass**, 0 failed, 0 skipped; line coverage **93.5%**, 6 Dec ([tests_run_8110922.json][V-tests]) | pass |
| **M4** Performance | p95 API response under 2 s with 50 users; p95 report time under 10 minutes | NFR1 and NFR2 rows | 11 ms; real-model reports 11.6 to 51.1 s. Both on one local machine | pass (local machine) |
| **M5** AI quality | On the frozen final test set, used once: at least 90% of cited sentences fully supported, lower 95% bound at least 85%; 0 invented citations; human label agreement at least 85% | [eval/live_eval.py], [eval/freeze_sets.py]. Saved runs only | Release ai-1.0: **103 of 138 = 74.6%** (0.67 to 0.81), set run twice. Candidates, delivered briefs only: 16 of 16, 25 of 26 = 96.2% and 65 of 68 = 95.6% on new requests, but 41 of 47 = 87.2% on the validation set. With briefs held for review also counted the last two are 102 of 107 = 95.3% and 52 of 58 = 89.7% (Section 3.4). 0 invented citations in every run. **Human agreement: blank (not done)** | **fail** |
| **M6** Output validation and reliability rules | At least 95% of seeded wrong sentences caught, including 20 mistyped sentences; 100% of rule tests pass | FR7 and FR9 rows. [test_rules_a15.py]: `test_mistyped_sentences_are_checked_like_facts` | 98.3% with the real model, saved; rules 20 of 20. The rules alone decide 19 of the 20 mistyped sentences correctly; the 20th needs the model check and was not run separately | pass |
| **M7** Security and privacy | No critical or high scan findings; no secrets in Git; input-policy and redaction tests pass | `make security`. CI: gitleaks, Trivy, CodeQL. Tests in NFR4 and NFR5 rows | bandit 0 findings, pip-audit 0 known vulnerabilities in 79 packages, 6 Dec ([security_bandit.json][V-bandit], [security_pip_audit.json][V-audit]). Trivy, CodeQL and gitleaks green in [CI][CI] on this commit | pass |
| **M8** Deployment and reproducibility | Docker Compose running in the cloud; a classmate sets up in under 30 minutes; one restore drill passed | NFR8 and NFR12 rows | Restore drill passed and the stack runs locally. **No cloud host. Classmate trial blank** | partial |
| **M9** Lifecycle | Evaluation sets frozen with hashes before tuning; at least one change taken through the full release gate and recorded in MLflow and the change log | [eval/freeze_sets.py], [eval/release_gate.py]. [test_release_gate_delivery.py] | Sets frozen on 28 Nov with SHA-256 hashes ([manifest.json]), re-verified at the start of every live run. Two candidates went through the gate; **both failed and were not promoted**. Recorded in JSON files and [docs/deviations.md], not in MLflow (D-18). The final test set was run twice | partial |
| **M10** Cost | AI spending within the US$200 cap; hosting within the estimate | NFR6 row | US$17.15 recorded; hosting US$0 (not deployed). **Invoice check blank** | pass (on recorded spend) |

---

## 2. Functional testing

### 2.1 Test summary (run / passed / failed)

One command, [eval/test_record.py], runs the whole suite with coverage and writes the record.

| Suite | Test files | Run | Passed | Failed | Skipped | What it needs |
|---|---|---|---|---|---|---|
| Unit | [tests/unit/][T-unit] (10 files) | 135 | 135 | 0 | 0 | nothing |
| Integration | [tests/integration/][T-int] (5 files) | 63 | 63 | 0 | 0 | PostgreSQL 16 with pgvector, Redis |
| AI regression | [tests/ai/][T-ai] (1 file) | 3 | 3 | 0 | 0 | nothing |
| End to end | [tests/e2e/][T-e2e] (1 file) | 4 | 4 | 0 | 0 | PostgreSQL, Redis, real Uvicorn and Celery processes |
| **Total, 6 Dec, commit `8110922`** | | **205** | **205** | **0** | **0** | 118.2 s |

Raw files: [tests_run_8110922.json][V-tests], [junit.xml][V-junit] (every test with its time),
[coverage.json][V-cov]. The same suite passed in GitHub Actions on this commit ([CI run 46302332706][CI]).
Earlier records are kept, not overwritten: 173 of 173 on commit `4f6c1e2` (29 Nov,
[tests_run_4f6c1e2.json][R-tests-old]) and 153 on commit `7dedd5d`. The count rose because tests were added
with each fix.

All model calls in these tests are answered by the simulator or by scripted fake providers (Section 5.2).
The tests therefore show that the system's logic is right. They do not show that a real model's output is good;
that is Section 3.

### 2.2 Unit and integration tests

| Area | Test file | Tests | What is checked |
|---|---|---|---|
| Evidence rules and validator rules | [test_rules_a15.py] | 55 | The 20 label cases, 20 seeded errors, 20 mistyped sentences, correct sentences not blocked, forecast wording per clause, added actor, added date, dropped hedge |
| Relevance and "answers the question" | [test_answer_the_question.py], [test_relevance.py] | 22 | Publication-only and repeated sentences, off-topic claims, source retry waits, causes of empty briefs |
| Simulator and output schemas | [test_simulator_and_schemas.py] | 15 | Each role's output matches its JSON schema; prompt files match the code; a prompt with the wrong schema version is refused |
| Model providers | [test_providers.py] | 8 | Request shape, error mapping, cancellation, source text cannot forge a source block |
| Connectors, settings, HTML | [test_connectors_settings_render.py] | 10 | RSS, Atom, GDELT and World Bank parsing; bounded retries; unsafe settings refused; HTML escaping |
| Text, language, redaction | [test_text_and_redact.py] | 8 | Passage matching, redaction of email, phone, IBAN, card and ID numbers, input policy |
| Duplicate grouping | [test_dedup_corpus.py] | 4 | No false merge; each grouping method fires; the cross-language miss is asserted as a known miss |
| API contract | [test_openapi_contract.py] | 2 | The published OpenAPI file matches the app; every `/v1` route needs a key |
| Release gate logic | [test_release_gate_delivery.py] | 11 | Missing, duplicated, unexpected or failed results fail the gate; stale result files are not used |
| API (integration) | [test_api.py] | 22 | Auth, validation, idempotency, clarification, limits, exports, publication, corrections, deletion |
| Model gateway (integration) | [test_gateway.py] | 15 | Budget reservation, retry, repair, fallback, circuit breaker, deadlines, cost booking |
| Pipeline (integration) | [test_pipeline.py] | 14 | The eight stages on PostgreSQL; exclusive stage claims; lost leases; the reaper; review routing |
| Ingestion and CLI (integration) | [test_ingest_cli.py] | 7 | Idempotent ingestion, grouping in the database, retrieval window, retention |
| Tracing (integration) | [test_tracing.py] | 5 | Spans for model calls and failed attempts; trace id returned to the client |

### 2.3 End-to-end tests of the main workflows

| Workflow | Test | How real it is | Result |
|---|---|---|---|
| Request, clarification answer, eight stages, delivery, reviewer publication, public page | [test_http_worker_flow.py]: `test_request_to_published_report_over_http` | Real HTTP to Uvicorn, real Celery workers and beat, PostgreSQL, Redis. Simulated model | pass, 5.3 s, 6 Dec |
| A worker is killed in the middle of a stage | `test_killed_worker_is_recovered_by_the_reaper` | `SIGKILL` on the worker process; shortened timers | pass, 32.0 s; brief delivered once |
| A model call hangs and ignores cancellation | `test_uncancellable_call_thread_recycles_the_child` | Real processes; injected hang | pass, 25.8 s |
| A stage ignores its soft time limit | `test_stage_that_swallows_the_soft_limit_is_killed_and_reaped` | Real processes; injected hang | pass, 30.4 s |
| The same main workflow on the Docker Compose stack | [ops/verify_stack.py] | 6 containers; simulated model | 11 of 11 checks, **saved** 29 Nov ([verify_stack.json][R-verify], [verify_stack.log][R-verify-log]) |
| The whole pipeline with real models and real sources | [eval/live_eval.py] | Claude models, live RSS, GDELT and World Bank | 10 of 10 final-test requests delivered, **saved** ([live_eval.json][R-live]). In the last candidate run 6 of 8 were delivered and 2 were held for review |
| Correction after publication | [test_api.py]: `test_correction_creates_a_new_version`, `test_published_report_is_immutable` | API with PostgreSQL | pass, 6 Dec |

### 2.4 Negative tests

Each row is something that should go wrong, the behaviour the design requires, and the tests that check it.
All tests listed passed on 6 Dec. The drills marked "saved" ran on real containers on 18 Nov ([drills.json][R-drills]).

| Case | Required behaviour | Test(s) |
|---|---|---|
| **Invalid inputs** | | |
| Unknown field, no question, bad country code, end date before start date, date too old, no `Idempotency-Key` | `400 invalid_request`, nothing stored | [test_api.py]: `test_validation_errors` |
| Answers that do not match the clarification questions | `400` | [test_api.py]: `test_clarification_flow_and_answer_validation` |
| Request text with a credential, a confidentiality marking, or a request for a private person's details | `422 rejected_by_input_policy`, in English and Arabic | [test_api.py]: `test_input_policy_and_redaction`. [test_text_and_redact.py]: `test_input_policy` |
| Request for a prediction or for investment advice | Not answered as asked: the planner returns a scope question | [test_api.py]: `test_planner_rules`. [eval/quality.py] clarification cases |
| No key, wrong key, requester using a reviewer or admin route | `401` or `403` | [test_api.py]: `test_auth`, `test_eval_purpose_needs_admin`, `test_key_management` |
| Change to a published brief | Refused; a correction creates a new version | [test_api.py]: `test_published_report_is_immutable` |
| Unsafe configuration: production without a key pepper, live mode without an API key, timers in the wrong order | The app refuses to start | [test_connectors_settings_render.py]: `test_settings_refuse_unsafe_configurations` |
| Feed with XML entity expansion or external entities | Refused | [test_connectors_settings_render.py]: `test_rss_refuses_entity_expansion_and_external_entities` |
| Source text that tries to close or forge a source block, or carries instructions for the model | Kept as data; never becomes a finding or a citation | [test_providers.py]: `test_source_text_cannot_close_or_forge_a_source_block`. [eval/quality.py] injection case: 5 of 5 checks, 6 Dec, with the simulated extractor |
| **Limits** | | |
| Third request on a key limited to 2 per hour | `429 rate_limited` | [test_api.py]: `test_rate_limit` |
| Seventh report while 6 are in progress | `429 busy` with `Retry-After: 60` | [test_api.py]: `test_admission_limit` |
| Budget for the purpose is used up | `429 budget_exhausted` before any model call; nothing stored | [test_api.py]: `test_budget_admission`. [test_gateway.py]: `test_budget_cap_refuses_the_call_before_it_is_made`, `test_concurrent_reservations_never_overspend`. Drill D3, saved |
| **Unavailable dependencies** | | |
| Redis (the queue) is down | `503 queue_unavailable`, nothing stored; service ready 0.7 s after restart | [test_api.py]: `test_queue_down_returns_503_and_stores_nothing`. Drill D4, saved |
| PostgreSQL goes down for about 8 s during a report | Readiness check returns 503; the report is delivered after restart with 0 duplicate rows | Drill D5, saved |
| The model provider is down on the primary and the fallback model | `provider_unavailable`; the circuit opens; the report waits and resumes | [test_gateway.py]: `test_both_models_down_is_provider_unavailable_and_opens_the_circuit`. [test_pipeline.py]: `test_provider_outage_waits_then_resumes`. Drill D1, saved: delivered 12.2 s after recovery |
| The planner's model fails | Clarification falls back to rules | [test_api.py]: `test_planner_model_failure_falls_back_to_rules` |
| A news source answers with errors or rate limits | Bounded retries with longer waits; the run continues without that source | [test_connectors_settings_render.py]: `test_retries_are_bounded`, `test_gdelt_parsing_and_text_errors`. [test_answer_the_question.py]: `test_rate_limited_source_waits_longer` |
| **Timeouts** | | |
| A model call times out | Goes straight to the fallback model, no retry on the slow one | [test_gateway.py]: `test_timeout_goes_straight_to_the_fallback`, `test_stage_deadline_and_cancel` |
| A stage passes its deadline | One retry, then the report goes to review | [test_pipeline.py]: `test_stage_deadline_retries_then_reviews` |
| A call or a stage hangs and ignores cancellation | The worker child is recycled or killed; the reaper restarts the stage | The two end-to-end tests in Section 2.3 |
| **Errors** | | |
| The model returns invalid JSON | One repair attempt; if it fails again the outcome is `invalid_output` and the report goes to review, never a brief built on bad output | [test_gateway.py]: `test_invalid_json_gets_one_repair_attempt`, `test_invalid_json_twice_is_invalid_output`. [test_pipeline.py]: `test_invalid_output_twice_sends_report_to_review`. Drill D2, saved |
| The model refuses | Not retried on the same model | [test_gateway.py]: `test_refusal_is_not_retried_on_the_same_model` |
| A stage raises an unexpected error | The stage lease is freed so that it can be retried | [test_pipeline.py]: `test_unexpected_error_frees_the_stage` |
| A worker dies, a queue message is lost, or a stage is delivered twice | The reaper recovers it; a stage is committed once | [test_pipeline.py]: `test_reaper_recovers_expired_leases_and_lost_calls`, `test_reaper_restarts_a_report_whose_message_was_lost`, `test_redelivered_stage_is_not_run_twice`, `test_fenced_commit_refuses_a_lost_lease`. Drill D6, saved |
| The validator would run on the same model as the writer | The report goes to review | [test_gateway.py]: `test_validator_independence`. [test_pipeline.py]: `test_validator_independence_sends_report_to_review` |

### 2.5 Coverage report

Line coverage of the `masader` package on 6 Dec: **93.5%** (3,019 of 3,228 statements), measured with
`coverage` 7.17.3 through `pytest-cov`. CI fails below 80%. Raw file: [coverage.json][V-cov].

| Package | Covered / statements | Coverage |
|---|---|---|
| `masader/processing` | 403 / 409 | 98.5% |
| `masader/simulated` | 214 / 220 | 97.3% |
| `masader/rules` | 188 / 194 | 96.9% |
| `masader/gateway` | 422 / 437 | 96.6% |
| `masader/connectors` | 188 / 195 | 96.4% |
| `masader` (top-level modules) | 263 / 278 | 94.6% |
| `masader/api` | 597 / 640 | 93.3% |
| `masader/store` | 69 / 79 | 87.3% |
| `masader/pipeline` | 659 / 760 | 86.7% |
| `masader/render` | 16 / 16 | 100% |

Limits of this figure: it is line coverage, not branch coverage. The least covered files are
`pipeline/tasks.py` (45%) and `pipeline/celery_app.py` (61%): they are the Celery task wrappers, which run
inside worker processes in the end-to-end tests where the coverage tool does not follow them.
`pipeline/stages/validate.py`, the validator stage, is at 80%. The live provider is tested with a fake
client, so the lines that call the real API are covered without a real call.

### 2.6 Failures that the tests and runs found

These are kept in the record on purpose.

| When | What failed | What was done |
|---|---|---|
| 18 Nov | First Docker Compose run: wrong path to the sample corpus, a missing `packaging` dependency in the image, a health check inherited by the scheduler | Fixed; an image smoke test was added to CI ([compose_stack.json][R-compose]) |
| 19 Nov | pip-audit reported known vulnerabilities in Starlette (CVE-2025-62727 and others) | Starlette upgraded; feeds parsed with `defusedxml` |
| 28 Nov | Simulated seeded-error detection 60 of 82 = 73%, then 68 of 83 = 82% after the forecast rule was fixed (Section 1.1, row 5): both below the 95% target | Later rule versions added checks for added actors and dates. Now 107 of 111 = 96.4%, but the generated set also gained error types since then, so the figures are not like for like |
| 29 Nov | First live run of the final test set delivered 1 of 10 briefs | Three pipeline bugs fixed (D-28); set run again |
| 29 Nov | CI security step failed: three bandit findings (SQL text built with an f-string) | The text is a module constant; the three lines are marked `# nosec B608` with the reason |
| 29 Nov | Release gate for candidate ai-1.1: 10 of 12 checks | Not promoted |
| 29 Nov | Release gate for candidate ai-1.3: 9 of 13 checks | Not promoted |

---

## 3. AI component evaluation

### 3.1 Model or algorithm

Masader has six model roles, one rule layer and one grouping algorithm. Routing is in [config/routing.yaml],
prompts in [prompts/][prompts], the active configuration in [config/active.yaml].

| Component | Model or algorithm | Job |
|---|---|---|
| Planner | Claude Haiku 5.5, with rules as fallback | Decides whether to ask clarifying questions |
| Extractor | Claude Sonnet 5.5 (fallback Haiku 4.5) | Extracts claims with a type and a word-for-word passage; marks whether a claim answers the question |
| Verifier | Claude Sonnet 5.5 (fallback Haiku 4.5) | Checks each claim against other sources: supports, contradicts, unrelated |
| Evidence labels | **Deterministic rules**, `rules-1.5.0` ([evidence_rules.py]). No model | Corroborated, single-source, disputed or insufficient, from independent origins and source tier |
| Writer | Claude Sonnet 5.5 (fallback Haiku 4.5) | Writes the brief from labelled claims only |
| Splitter | Claude Haiku 5.5 | Splits the brief into single checkable assertions |
| Output validator | Deterministic rules, then a support check on Claude Haiku 5.5, **never the writer's model** | Blocks a sentence that is not supported by its cited evidence; one rewrite, then removal |
| Duplicate and origin grouping | URL and text hashes, word-shingle overlap, attribution phrases, embedding similarity. The embedder is a **hashing substitute** for the designed multilingual MiniLM (D-02) | Groups copies of one original report |
| Judge (evaluation only, not part of the product) | Claude Opus 5.5, a different model from every pipeline role | Labels each cited sentence supported, partly supported, not supported or no citation, and relevant or not |

Two configurations appear in the results. **Release ai-1.0** is the published version (v1.0.0): writer v1.1,
extractor v1.1, support check v1.0, rules-1.3.0. **Candidate ai-1.3** is what `main` holds now: writer v1.2,
extractor v1.2, support check v1.2, rules-1.5.0, 18 RSS feeds. It was never promoted. Candidates ai-1.1 and
ai-1.2 are intermediate steps.

### 3.2 Data

| Data | Size | Used for | Notes |
|---|---|---|---|
| Frozen request sets, [eval/sets/][sets] | 28 candidate requests in 2 strata (economy, trade and energy; security and diplomacy), drawn with seed 20261128 into development 4, validation 8, final test 10, reserve 6 | Development and validation: tuning. Final test and reserve: testing | Frozen on 28 Nov with SHA-256 hashes in [manifest.json]; verified at the start of each live run. Each request is "the last 7 days", so the source articles are whatever the live feeds held on 29 Nov |
| Fresh sets, [fresh.csv] and [fresh2.csv] | 8 requests each | One test run each, for candidates ai-1.2 and ai-1.3 | **Written by the author, not drawn at random**, because all 28 drawn requests had been used. Frozen before their runs. Their topics differ, so the two runs are not a controlled comparison |
| Synthetic corpus, [data/sample/][sample] | 37 news items in English and Arabic with fictional outlets, 26 true origin groups, one injected hostile item, 12 World Bank rows | Repeatable tests, duplicate grouping, seeded errors | Written for the project. Results on it say nothing about real news |
| Hand-written cases, [eval/cases_e3.py] | 20 rule cases (A15), 20 seeded wrong sentences in 8 error types, 10 correct sentences, 20 mistyped sentences | Rules and validator | The simulator's lexical check was written knowing the 20 seeded sentences, so results on them are optimistic |
| Generated seeded errors, [eval/seeded_errors.py] | Each sentence of a fresh brief, changed in up to 12 ways: wrong number, wrong date, wrong speaker, flipped direction, negation, added clause, added actor, added date, dropped hedge, removed attribution, forecast wording, dropped citation | Validator | The set is rebuilt from a new brief in each run, so its size differs between runs (61 to 160 sentences) |

### 3.3 Metrics

| Metric | Definition | Threshold set before testing |
|---|---|---|
| Fully supported | Share of cited sentences in **delivered** briefs that the judge labels fully supported by the cited evidence. A brief held for review is not delivered. The saved runs also scored the sentences of held briefs, so wherever a run held briefs Section 3.4 gives two counts: **delivered briefs only** (this definition) and **all scored briefs** (delivered and held for review) | At least 90%, lower 95% bound at least 85% (M5) |
| Invented citation | A sentence cites a claim or passage that does not exist | 0 (M5) |
| Seeded errors caught | Share of deliberately wrong sentences that the validator blocks | At least 95% (M6) |
| Correct sentences wrongly blocked | Share of unchanged, correct sentences that the validator blocks | none set; reported |
| Rule cases | Share of the 20 constructed cases with the expected label | 100% (M6) |
| Relevant; useful per requested brief | Share of cited sentences that answer the question; supported and relevant sentences per requested brief, empty briefs counted. In the delivered-only count a brief held for review adds no sentence, because the requester did not receive it | none set (added later, Section 1.1); reported |
| Grouping precision and recall | Over all pairs of the 37 corpus items, against the true groups | none set (Section 1.1, row 7) |
| Human label agreement | Agreement between two people scoring the same sentences | At least 85% (M5); **not measured** |

Intervals are Wilson 95% intervals for single proportions, and a bootstrap over whole requests where the
result file gives one. All quality labels come from the automated judge. No person has scored a sentence yet.

### 3.4 Results

All rows are **saved** results of paid live runs on 29 November with real Claude models and live sources.
They were not repeated on 6 Dec. Full tables, run by run: [docs/review_round_results.md].

| Configuration and request set | Briefs | Cited sentences fully supported | Relevant | Useful per requested brief | Seeded errors caught | Correct sentences wrongly blocked | Raw file |
|---|---|---|---|---|---|---|---|
| **Release ai-1.0**, final test, 10 requests (second run of this set), judge v1 | 10 delivered | **103 of 138 = 74.6%** (0.67 to 0.81) | 54 of 138 = 39.1% | 4.0 | 118 of 120 = 98.3% (0.941 to 0.995) | 7 of 27 | [live_eval.json][R-live], [seeded-only run][R-seeded] |
| Candidate ai-1.1, held-out reserve, 6 requests, one run | 6 delivered, 3 empty | 16 of 16 (0.81 to 1.00) with judge v2; 11 of 16 with judge v1 | 10 of 16 = 62.5% | 1.67 | 140 of 140 | 3 of 24 | [live_eval_reserve.json][R-reserve] |
| Candidate ai-1.2, first fresh set, 8 requests, one run | 8 delivered, 5 empty | 25 of 26 = 96.2% (0.75 to 1.00) | 26 of 26 | 3.12 | 160 of 160 | 2 of 28 | [live_eval_fresh.json][R-fresh] |
| Candidate ai-1.3, second fresh set, 8 requests, one run. **Delivered briefs only** (the M5 measure) | 6 delivered, 1 of them empty | **65 of 68 = 95.6%** (0.917 to 1.00) with judge v2; 53 of 68 = 77.9% with judge v1 | 66 of 68 | 7.88 (10.5 per delivered brief) | 61 of 61 | 3 of 12 | [delivered_only.json][V-deliv] |
| The same run, **all scored briefs**: the 6 delivered and the 2 held for review | 6 delivered, 2 held for review, 1 empty | 102 of 107 = 95.3% (0.929 to 0.982) with judge v2; 81 of 107 = 75.7% with judge v1 | 103 of 107 | 12.25 | same run | same run | [live_eval_fresh2.json][R-fresh2] |
| Candidate ai-1.3, validation set, 8 requests (release gate). **Delivered briefs only** (the M5 measure) | 5 delivered, 1 of them empty | **41 of 47 = 87.2%** (0.786 to 1.00) with judge v2; 28 of 47 = 59.6% with judge v1 | 45 of 47 | 4.88 (7.8 per delivered brief) | 129 of 129 | 2 of 23 | [delivered_only.json][V-deliv] |
| The same run, **all scored briefs**: the 5 delivered and the 3 held for review | 5 delivered, 3 held for review, 1 empty | 52 of 58 = 89.7% (0.806 to 1.00) with judge v2; 36 of 58 with judge v1 | 56 of 58 | 6.25 | same run | same run | [release_gate.json][R-gate13] |

**Two counts for the two ai-1.3 runs.** M5 and Section 3.3 define the support rate on delivered briefs. The
scripts that ran the live evaluations and the release gate also scored the sentences of briefs that were held
for review and never delivered, and their summaries give the rate over all scored briefs. On 6 Dec
[eval/delivered_only.py] counted both populations again from the saved per-sentence judge labels, with no model
call. It reproduces all 8 saved all-scored figures, and the delivered-only rows above come from it. In the
first three rows of the table every brief was delivered, so the two counts are the same. The intervals in these
four rows are bootstraps over whole requests; the Wilson intervals of the two delivered-only figures are
0.878 to 0.985 (second fresh set) and 0.748 to 0.940 (validation set). Counting only delivered briefs moves the
second fresh set up by about 0.3 points and the validation set down by about 2.4 points. It changes no
verdict.

Other AI results, **6 Dec** unless marked:

| Component | Result | Raw file |
|---|---|---|
| Evidence rules | 20 of 20 cases | [quality.json][V-quality] |
| Clarification | 8 of 8 cases (re-test) | [quality.json][V-quality] |
| Prompt injection through a source item | 5 of 5 checks with the simulated extractor. A real model's resistance was not measured | [quality.json][V-quality] |
| Duplicate grouping | Precision 1.00, recall 0.636; same-language recall 1.00, cross-language recall 0.20 | [quality.json][V-quality] |
| The designed MiniLM embedder in place of the hashing substitute, **saved** | Precision 0.636, recall 0.636: no better across languages and 8 false merges, with thresholds not re-tuned. The substitute stays the default | [live_eval.json][R-live], key `embeddings` |
| Seeded errors with the simulated lexical check | Hand-written set: 20 of 20 caught, 3 of 10 correct sentences blocked. Generated set: 107 of 111 caught (0.911 to 0.986), 0 of 16 blocked. The four misses: 2 direction flips, 2 removed attributions | [seeded_errors.json][V-seeded] |

**Release gates.** A candidate replaces the release only if it passes [eval/release_gate.py]. Both runs failed.

| Candidate | Checks passed | Failed checks | Decision | Raw file |
|---|---|---|---|---|
| ai-1.1 | 10 of 12 | Paired quality change against the release with the same judge: −15.5 points (interval −34.6 to −4.9, limit −5). Replay rehearsal: 1 of 4 briefs held for review | not promoted | [release_gate.json (ai-1.1)][R-gate11] |
| ai-1.3 | 9 of 13 | Support 0.897, below 0.90. Lower bound 0.806, below 0.85. Paired change −19.9 points (interval −36.4 to +8.8, 6 requests). 23% slower than the release (51.8 s against 42.1 s; limit 15%) | not promoted | [release_gate.json (ai-1.3)][R-gate13] |

The gate's quality checks use the all-scored count. On delivered briefs only, ai-1.3 has 41 of 47 = 0.872
with a lower bound of 0.786, so the same two support checks fail. For ai-1.1 the validation count moves from
70 of 71 to 48 of 49 (7 of 8 briefs delivered), which still passes the support check; its two failed checks are
the paired change and the replay rehearsal, not the support rate. The paired change counts every scored brief on both sides, and in the release's own
validation run only 3 of 8 briefs were delivered. Only 1 request was delivered with scored sentences by both
the release and each candidate, so no delivered-only paired figure can be given ([delivered_only.json][V-deliv]).
Both decisions stay as they were.

### 3.5 Comparison with simple baselines

Three comparisons, each against something trivial. The first two are computed by [eval/baselines.py] on
6 Dec with no model call ([baselines.json][V-base]). The baselines and their one setting are fixed in that
file and were not changed after the first run.

**(a) Duplicate grouping, 37-item corpus, 22 true pairs.**

| Method | True pairs found | False pairs | Precision | Recall |
|---|---|---|---|---|
| No grouping (baseline) | 0 | 0 | none | 0.000 |
| Exact copies only: same URL or same text hash (baseline) | 1 | 0 | 1.00 | 0.045 |
| Same headline after lower-casing and removing punctuation (baseline) | 2 | 0 | 1.00 | 0.091 |
| **Masader grouping** (shingle overlap, attribution phrases, hashing embedder) | 14 | 0 | 1.00 | 0.636 |
| Masader grouping with the designed MiniLM embedder, saved | 14 | 8 | 0.64 | 0.636 |

**(b) Output validator on seeded errors.** "Accept all" is the system with no validator. "Word overlap" is
one rule: block a sentence when more than 30% of its content words are missing from the cited evidence.

Simulated mode, 6 Dec. Hand-written set: 20 wrong and 10 correct sentences. Generated set: 111 wrong and 16 correct sentences.

| Validator | Hand-written: wrong sentences caught | Hand-written: correct sentences blocked | Generated: wrong sentences caught | Generated: correct sentences blocked |
|---|---|---|---|---|
| Accept all (baseline) | 0 of 20 = 0.0% | 0 of 10 | 0 of 111 = 0.0% | 0 of 16 |
| Word overlap (baseline) | 8 of 20 = 40.0% | 3 of 10 | 31 of 111 = 27.9% | 0 of 16 |
| Rules only | 17 of 20 = 85.0% | 0 of 10 | 94 of 111 = 84.7% | 0 of 16 |
| **System:** rules, then the simulated lexical check | 20 of 20 = 100.0% | 3 of 10 | 107 of 111 = 96.4% | 0 of 16 |

Real model, **saved** runs. Each saved file records whether the rules or the model blocked a sentence, so
"rules only" is counted from the same run with no new model call. Generated sets.

| Saved live run | Rules only: caught | Rules only: correct blocked | System (rules, then Claude Haiku): caught | System: correct blocked |
|---|---|---|---|---|
| Release ai-1.0, final test | 76 of 120 = 63.3% | 0 of 27 | 118 of 120 = 98.3% | 7 of 27 |
| Candidate ai-1.1, reserve | 124 of 140 = 88.6% | 1 of 24 | 140 of 140 = 100.0% | 3 of 24 |
| Candidate ai-1.2, first fresh set | 144 of 160 = 90.0% | 0 of 28 | 160 of 160 = 100.0% | 2 of 28 |
| Candidate ai-1.3, second fresh set | 56 of 61 = 91.8% | 1 of 12 | 61 of 61 = 100.0% | 3 of 12 |
| Candidate ai-1.3, validation set | 113 of 129 = 87.6% | 1 of 23 | 129 of 129 = 100.0% | 2 of 23 |

**(c) The whole pipeline against the published release as baseline.** A candidate is compared with release
ai-1.0 on the same requests with the same judge (v1) inside the release gate. Support, report time and cost
are compared on the same validation requests. **Relevance is not:** the release and the candidate were labelled
for relevance on different request sets, so the relevance row reports two separate results and is not a
comparison.

| Measure | Baseline: release ai-1.0 | Candidate ai-1.3 | Reading |
|---|---|---|---|
| Fully supported, paired on the 6 validation requests that have scored sentences on both sides, judge v1 on both, all scored briefs | reference | −19.9 points (interval −36.4 to +8.8) | Not better than the baseline by the old judge. The interval includes zero, so the fall is not certain either. Briefs held for review are counted on both sides (release: 5 of 8 held in that run; candidate: 3 of 8) |
| Relevant to the question. **Different request sets: two separate results, not a comparison** | 54 of 138 = 39.1% on the final test set (10 requests, all delivered) | Delivered briefs only: 45 of 47 = 95.7% on the validation set and 66 of 68 = 97.1% on the second fresh set. All scored briefs: 56 of 58 = 96.6% and 103 of 107 = 96.3% | **No improvement is claimed.** The rates come from different requests, and the rate depends strongly on the requests: candidate ai-1.1 had 10 of 16 = 62.5% on the reserve set and 68 of 71 = 95.8% on the validation set. The release's sentences on the validation requests were never labelled for relevance, so a same-request comparison does not exist |
| p95 report time, the same 8 validation requests | 42.1 s | 51.8 s | 23% slower (more sources to read) |
| Mean recorded cost per report, the same 8 validation requests | US$0.123 | US$0.102 | Lower |
| Correct sentences wrongly blocked, hand-written set | 1 of 10 | 5 of 10 | Worse |

**What the baselines show.** (a) Hash equality and equal headlines find 1 and 2 of the 22 true
pairs; the system finds 14 with no false pair, so the grouping logic is worth having. All of its gain is inside
one language. (b) With no validator every seeded error reaches the reader, and a single word-overlap rule
catches only 28% to 40%. The deterministic rules alone catch 63% to 92% and almost never block a correct
sentence, but they are **below the 95% target in every set**. Adding the model check is what reaches the target
(98% to 100%), and it is also where most wrongly blocked sentences come from (all 7 of 7 for the release). The
model check is therefore necessary, and its side effect is the price. (c) On the same validation requests the
candidate is not shown to be better than the published release on support, is slower, and costs less per
report, which is why the gate kept the release. The candidate's relevance rates are high, but they were
measured on other requests than the release's 39.1%, so this file does not claim that relevance improved. That
claim needs both versions labelled on the same requests, which was not done.

### 3.6 How invalid or incorrect AI outputs are detected and handled

| Problem with a model's output | How it is detected | What the system does | Evidence |
|---|---|---|---|
| Not valid JSON, or does not match the role's schema | Schema validation of every model output in the gateway | One repair attempt, then the fallback model; if still invalid the report is held for human review. A brief is never built on invalid output | [test_gateway.py]: `test_invalid_json_gets_one_repair_attempt`, `test_invalid_json_twice_is_invalid_output`. Drill D2, saved. Live, saved: 216 of 216 calls in the final-test run were valid |
| Timeout, provider error or refusal | Call timeout and stage deadline; error class from the provider | Timeout: fallback model. Error: one retry, then fallback. Both models down: the report waits and resumes. Refusal: no retry on the same model | [test_gateway.py], [test_pipeline.py]: `test_provider_outage_waits_then_resumes`. Drill D1, saved |
| The extractor returns a passage that is not in the source | Word-for-word passage check against the stored item | The claim is dropped and the brief carries a note | [test_simulator_and_schemas.py]. Live, saved: 0 invented passages in the final test; 1 claim dropped in the ai-1.3 gate run |
| A sentence cites nothing, or cites a claim that does not exist | Deterministic rule in the validator | Blocked | [test_rules_a15.py]. 0 invented citations in every live run |
| A sentence changes a number, date, speaker or direction, adds an actor or a date, drops a hedge, or states a forecast as fact | Deterministic rules ([evidence_rules.py]) | One rewrite by the writer, then removal | [test_rules_a15.py]. Section 3.5 (b) |
| A sentence says more than the evidence supports in ways rules cannot see | Support check on a second, different model | One rewrite, then removal | Seeded errors, Section 3.4 |
| A sentence is true but does not answer the question, only gives a publication date, or repeats another sentence | Relevance rules and the support check's `answers_question` field | Left out of the brief; if nothing is left the brief says which question is unanswered | [test_answer_the_question.py], [test_relevance.py]. [test_pipeline.py]: `test_sentence_that_does_not_answer_the_request_is_left_out` |
| Too many sentences of one brief fail (more than 20%) | Count in the validate stage | The brief is not delivered; it is held for a reviewer | Live, saved: 2 of 8 (fresh2) and 3 of 8 (validation) held for review |
| The validator would share a model with the writer | Check at call time | The report is held for review | [test_pipeline.py]: `test_validator_independence_sends_report_to_review` |
| Instructions hidden in a source text | Source text is passed as data inside marked blocks that it cannot close | The instruction is not followed; the item is not cited | [test_providers.py]: `test_source_text_cannot_close_or_forge_a_source_block`. Injection case 5 of 5 (simulated extractor only) |
| A model call would exceed the budget | Reservation before the call | The call is refused and the request gets `429 budget_exhausted` | [test_gateway.py]. Drill D3, saved |
| Any output that got through | Each brief records model, prompt and rule versions and every sentence links to its passage | A reviewer can withdraw a brief or issue a corrected version | [test_api.py]: `test_correction_creates_a_new_version` |

**Where this handling is itself wrong.** The validator removes correct sentences. In the fresh2 run it removed
58 sentences and the judge labels 46 of them supported (27 of the 58 were removed as repeats, publication-only
or off the question, which is intended). On the validation set it removed 50, of which 47 were judged supported.
Measured in the seeded test, 7 of 27 correct sentences were blocked for the release and between 2 of 28 and
3 of 12 for the candidates. The system is built to fail on the careful side: it prefers a shorter brief, an
empty brief or a human review to an unsupported sentence. The cost is lost content and more reviewer work.

### 3.7 What the AI results mean

* **The release does not meet M5.** 74.6% is below 90% and the whole interval lies below the target.
* **No candidate reliably meets M5.** On delivered briefs the best single run (65 of 68 = 95.6%, lower bound
  0.917) is above the target, but the same candidate scored 41 of 47 = 87.2% (lower bound 0.786) on the
  validation set in the same hour, failed the release gate, and the two judge versions differ by about 20
  points on the same sentences. With briefs held for review also counted, the two figures are 95.3% (lower
  bound 0.929) and 89.7% (lower bound 0.806), and the reading is the same. The honest summary is "close to the
  target, not reliably above it".
* **The checks do what they were built for.** No invented citation appeared in any live run, and seeded
  errors are caught at 98% or more with the real model.
* **Usefulness is limited by sources, not by the checking.** 3 of 6 briefs (ai-1.1, reserve set) and 5 of 8
  (ai-1.2, first fresh set) were empty when the feeds held nothing on the topic or GDELT refused the queries.
  After the source list was widened for ai-1.3, 1 of 8 briefs was empty on the second fresh set, but those are
  different requests, so that alone does not show an effect. The only same-request evidence is the validation
  set: 3 of 8 briefs had no sentence with ai-1.1 and 1 of 8 with ai-1.3, one run each on live feeds a few hours
  apart. This is an indication, not a controlled result.
* **Everything rests on an automated judge.** Until two people score the prepared sheets, the support rates
  are a model's opinion of another model's work.

---

## 4. Non-functional testing

All figures marked **6 Dec** were measured on one machine with 4 CPUs and 15 GiB of memory that ran the API,
the workers, PostgreSQL, Redis and the load generator together (Section 6.1). They are not figures for a
deployed server.

| Property | Target (set before testing) | How it was measured | Measured result | Status |
|---|---|---|---|---|
| **Response time**, read API | p95 under 2 s with 50 users (NFR1) | [perf/run_load.py]: 50 Locust users with 1 to 3 s think time for 3 minutes, API with 2 Uvicorn workers | **6 Dec:** p50 8 ms, **p95 11 ms**, p99 24 ms; 4,439 requests, 0 failures ([load_nfr1.json][V-load]). Saved 19 Nov: p95 11 ms | pass |
| **Throughput**, read API | none set | [perf/step_load.py]: the same users in steps of 60 s | **6 Dec:** 0 failures at every step from 50 to 800 users; **351 requests/s at 800 users** with p95 710 ms, still inside the 2 s target. The knee is between 400 and 800 users (table below) ([load_steps.json][V-steps]) | measured, no target |
| **Report time**, real models | p95 under 10 min from admission (NFR2 a) | [eval/live_eval.py], one report at a time | **Saved:** 11.6 to 51.1 s, median 30.0 s, 10 reports ([live_eval.json][R-live]). Candidate ai-1.3: p95 51.8 s | pass |
| **Report time and throughput under a burst** | 7th report in progress is refused; admitted reports p95 under 10 min | [eval/report_time.py]: 10 requests at once on real workers; **simulated** model latency equal to each role's full time budget | **6 Dec:** 10 of 10 delivered; 333 to 381 s from admission to delivery (limit 600 s); 4 of 10 were first refused with `429 busy` and admitted about 6 minutes later, so counted from first submission the median was 374 s and the longest 745 s. Throughput: 10 briefs in 12.4 minutes with at most 6 in progress ([report_time.json][V-burst]) | pass for (a); (b), (c) not measured |
| **Resource usage** | Container limits at most 6.2 GiB in total (NFR10) | `docker stats` on the idle stack; [perf/sample_resources.py] every 5 s during the burst | **Saved:** idle Docker stack 770 MiB (largest: worker-llm 272 MiB). **6 Dec**, processes without containers: API 219 MiB (4 processes), workers 939 MiB (13 processes), scheduler 77 MiB, Redis 8 MiB, PostgreSQL 1,175 MiB (51 processes); peak 2408 MiB in total. Shared memory is counted once per process, so the PostgreSQL figure and the total are overstated. CPU stayed under 0.4 cores because the simulated models only wait ([resource_summary.json][V-res], [resource_samples.csv][V-res-csv]) | partial: limits not set in Compose |
| **Recovery after failure** | A failed dependency or worker must end in a delivered brief or a clear refusal, never a duplicate or a lost report | [eval/drills.py] on real containers with injected faults and shortened timers; end-to-end tests | **Saved 18 Nov:** 12 of 12 drills ([drills.json][R-drills]). Provider down: delivered 12.2 s after recovery. Redis down: `503`, ready 0.7 s after restart. PostgreSQL down about 8 s: delivered, 0 duplicate rows. Worker killed: delivered 26.5 s later, stage run twice, committed once. **6 Dec:** the three worker-failure end-to-end tests pass (32.0 s, 25.8 s, 30.4 s for the whole test) | pass (drills not repeated on 6 Dec: they need Docker) |
| **Backup and restore** | RPO 24 h, RTO 4 h (NFR12) | [ops/backup.sh], [ops/restore.sh] into a new empty database | **Saved:** restore 0.41 s; row counts and checksums identical ([restore_drill.json][R-restore]). Small database, same machine | partial |
| **Security: static analysis** | No high or critical finding (M7) | `bandit -r masader` | **6 Dec:** 0 findings in 4,241 lines ([security_bandit.json][V-bandit]). Three earlier findings are annotated in the code with the reason | pass |
| **Security: dependencies** | No known vulnerability | `pip-audit -r requirements.txt` | **6 Dec:** 0 known vulnerabilities in 79 packages ([security_pip_audit.json][V-audit]) | pass |
| **Security: secrets, image, code scanning** | No secret in Git; no fixable high or critical image finding | gitleaks over the whole history, Trivy on the image and on the Dockerfile and Compose file, CodeQL | Green in [CI run 46302332706][CI] and the CodeQL run on commit `8110922`. Not run locally on 6 Dec | pass |
| **Security: access and input** | Every `/v1` route needs a key; roles enforced; personal data redacted; hostile XML and source text refused | Tests in Section 2.4 | **6 Dec:** all pass | pass |
| **Cost** | At most US$200 (NFR6, M10) | Provider token counts times list prices, recorded per call | **Saved:** US$0.13 per brief on average and US$0.33 at most (release, final test); US$17.15 across all 13 saved live runs. Not compared with the invoice | pass on recorded spend |
| **Observability** | none set | One report traced through OpenTelemetry to Jaeger | **Saved:** 442 spans across API and worker in one trace ([tracing.json][R-tracing]) | measured, no target |
| **Availability** | At least 99% (NFR3) | not measured | No deployment | fail (not measured) |

Read throughput in steps, 6 Dec (60 s per step, same machine, API with 2 Uvicorn worker processes):

| Users | Requests/s | p50 ms | p95 ms | p99 ms | Failures |
|---|---|---|---|---|---|
| 50 | 24.8 | 8 | 13 | 45 | 0 |
| 100 | 48.4 | 8 | 15 | 51 | 0 |
| 200 | 98.3 | 8 | 21 | 110 | 0 |
| 400 | 195.8 | 9 | 49 | 270 | 0 |
| 800 | 351.1 | 150 | 710 | 1100 | 0 |

At 800 users the median rose from 9 ms to 150 ms and the two API processes used 1.67 CPU cores between them
([resource_summary_steps.json][V-res-steps]), so the API is close to its limit there: about 350 requests per
second is the practical ceiling of two workers on this machine. No higher step was tried, and the load generator
shared the machine.

No penetration test and no dynamic scan (the proposal named OWASP ZAP) was run.

---

## 5. Limitations

### 5.1 Limitations of the system

1. **AI quality is below target** for the release and unproven for the candidates (Section 3.7).
2. **The validator removes correct sentences**, between 7% and 26% in the generated seeded tests and 5 of 10
   in the hand-written set for the latest candidate.
3. **Briefs can be empty or held for review.** With the latest candidate, 1 of 8 briefs was empty and 2 to 3
   of 8 were held for review.
4. **GDELT, the widest news source, refused between a third and two thirds of the queries** (HTTP 429) in every live run.
5. **Copies across Arabic and English are mostly not grouped** (recall 0.20), so the same report in two
   languages can count as two independent sources.
6. **Not deployed.** There is no cloud host, no public address, no TLS run, and no availability figure.
7. **English output only**, one topic area, no web app, no watched topics (FR12, FR14 to FR17 not built).
8. **The current `main` configuration is an unpromoted candidate** (ai-1.3). The published release is ai-1.0.

### 5.2 Mocked and simulated components

| Component in the tests | What stands in for the real thing | Where it is used | What it means for the results |
|---|---|---|---|
| The language models | A deterministic **heuristic simulator** ([masader/simulated/heuristics.py][sim]), `MODEL_MODE=simulated`. Its output is marked `sim:` and briefs show a banner | All 205 tests, the load and burst tests, the drills, the Docker stack check, the 6 Dec quality scripts | These results validate the system's logic, limits and recovery. They say nothing about real model quality. Real models were used only in the saved live runs of Section 3.4 |
| The model provider's failures | Scripted fake providers and injected faults (errors, timeouts, invalid JSON, refusals, hangs) | Gateway, pipeline and end-to-end tests; drills | The real provider's failure behaviour was not observed, apart from live calls that all succeeded |
| The Anthropic client | A fake client object | [test_providers.py] | The request shape is checked without a network call |
| News sources | A **synthetic 37-item corpus** with fictional outlets and a 12-row World Bank fixture; recorded responses for connector tests | All tests and 6 Dec scripts | Real feeds were used only in the saved live runs |
| The multilingual embedding model | A **hashing embedder** with no cross-language meaning (D-02) | Everywhere, including the live runs | Cross-language grouping and semantic retrieval are weaker than designed |
| Model latency | **Simulated latency** equal to each role's time budget (`SIM_LATENCY_SCALE=60`) | Burst test | Report times under a burst are for simulated latency. Real-model report times exist only for one report at a time |
| Timers | Shortened leases and deadlines | Drills and end-to-end failure tests | Recovery times with production timers (5-minute lease) are longer and were not measured |
| Object storage | A local directory in place of S3 (D-14) | Everywhere | The S3 class is not exercised |
| The production host | One development machine or CI runner; load generator on the same machine | All performance figures | Network latency and a separate client machine are not included |
| The human scorers | An **automated judge** (Claude Opus 5.5) | All support and relevance figures | Section 5.4 |

### 5.3 Measured results and estimates

**Measured** (raw file linked where the figure is given): every number in Sections 1 to 4.
"Recorded spend" is measured from provider token counts, but the prices are list prices from
[config/routing.yaml], so the dollar figures are computed, and they have not been compared with the invoice.

**Estimates and assumptions, not measured:**

| Item | Estimate | Basis |
|---|---|---|
| Report time under a burst with real models | Similar to or below the simulated 6 minutes | Real single reports took under 1 minute; never run as a burst with real models |
| Recovery time with production timers | About 5 minutes for a killed worker (one lease) | Design value; the drill used shortened timers and measured 26.5 s |
| Memory in containers under load | Close to the process figures of Section 4 | Not measured in containers under load |
| Search time at 255,500 items | Under 500 ms | Design experiment in the architecture at 200,000 items, not repeated on the built system |
| Hosting cost | About US$80 per month | Architecture estimate; nothing was deployed |
| Real spend | Close to recorded spend | The judge's calls are made outside the gateway, so they are costed but **not counted against the budget cap**; the demo recording run is not in the saved files |
| Quality on other weeks and topics | Unknown | One day of live sources (29 Nov), 44 distinct requests in total |

### 5.4 Limitations of the testing

1. **No human scoring.** The judge is a model. The two judge versions disagree by about 20 points on the same
   sentences, and only people can say which is right.
2. **Small sets and one day.** 6 to 10 requests per test set, all run on 29 November. Intervals are wide and
   run-to-run variation was not measured.
3. **The final test set was run twice** and later test sets were written by the author, not drawn at random.
4. **Some results are re-tests** after a fix on the same cases: clarification (8 of 8), the forecast rule,
   and the simulated seeded-error figure.
5. **The simulator's lexical check was written knowing the 20 hand-written seeded sentences.**
6. **Performance was measured on one machine**, with the load generator beside the API, at 37 stored items.
7. **The 6 Dec re-run was made by the author's AI assistant (Claude) in a clean cloud container**, not by a
   second person, and on a machine of the same kind as the development machine. AI assistance is declared in
   [docs/declaration.md].
8. **Coverage is line coverage**; the Celery task wrappers are covered only through end-to-end tests.
9. **Not repeated on 6 Dec** (no Docker and no API key in that environment): the six container drills, the
   Docker stack check, the restore drill, Trivy, gitleaks and CodeQL (these three ran in CI on the same commit),
   and every live model run.
10. **The saved run summaries count briefs that were held for review.** M5 is defined on delivered briefs.
    The delivered-only figures were counted on 6 Dec from the saved judge labels ([eval/delivered_only.py]).
    The scripts that ran the live evaluations and the release gate were not changed, so their saved files and
    [docs/review_round_results.md] still show the all-scored figures.
11. **Relevance was never compared on the same requests** for the release and a candidate, and a paired
    comparison of support on delivered briefs only is not possible with the saved runs (Section 3.5 c).

### 5.5 Checks that need a person (not done; results left blank)

| Check | Needed for | Material prepared | Result |
|---|---|---|---|
| Two people score the same held-out sentences without seeing the judge | M5 | [human_scoring_protocol.md], [scoring_pack/][pack] | *blank* |
| A classmate starts the system from the README alone, timed | M8, NFR8 | [readme_trial_form.md] | *blank* |
| Recorded spend compared with the provider invoice | M10, NFR6 | [invoice_check.md] | *blank* |
| User sessions with the target users | usefulness | [user_session_form.md] | *blank* |

---

## 6. How to reproduce

### 6.1 Environment requirements

| Need | Version used on 6 Dec | Notes |
|---|---|---|
| Operating system | Linux x86_64 (Ubuntu 24.04, kernel 6.18), 4 CPUs, 15 GiB memory | Any Linux or macOS with Docker should work |
| Python | 3.13.18 | 3.12 or 3.13; CI uses 3.12 |
| PostgreSQL with pgvector | 16.15 with pgvector 0.6.0, on `localhost:5432`, user, password and database all `masader` | `make services` starts `pgvector/pgvector:pg16` in Docker |
| Redis | 7.0.15 on `localhost:6379` | `make services` starts `redis:7.4-alpine` |
| Python packages | Direct dependencies are pinned in [requirements.txt] and [requirements-dev.txt]. Indirect dependencies are not pinned: 10 of the 150 installed packages were newer on 6 Dec than on 29 Nov, and the tests pass with both sets. The installed set is in [pip_freeze.txt][V-freeze] | A lock file would remove this drift; there is none |
| Docker with Compose | Needed for step 2 (`make services` starts the two containers), unless PostgreSQL 16 with pgvector and Redis 7 are already running locally as in the two rows above. Always needed for step 7 | Not available in the 6 Dec environment: step 2 used locally installed services (Section 6.4) and step 7 was not run |
| Anthropic API key | only for step 8 | paid; a few US dollars per run |

No API key, account or network access to a model is needed for steps 1 to 6: `MODEL_MODE=simulated` is the
default. Docker is needed for step 2, unless the two services already run locally, and for step 7. The machine and package versions of the 6 Dec run are in [environment.txt][V-env].

### 6.2 Commands

```bash
# 1. Get the code and install (24 s on 6 Dec with a warm pip cache; a few minutes on a new machine)
git clone https://github.com/maryamrra90-create/masader.git && cd masader
git checkout 5f583fd28a0cf4fd756e264761d293d8339da921
# ^ The pinned validation checkout: it holds this file, the five evaluation scripts and the December raw results.
#   Product commit: 8110922. `git diff 8110922 5f583fd -- masader tests` prints nothing (same product code and tests).
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt

# 2. Start PostgreSQL and Redis, create the schema, load the synthetic corpus
make services                   # NEEDS DOCKER: starts the PostgreSQL and Redis containers. Skip this line only if
                                # PostgreSQL 16 with pgvector and Redis 7 already run locally (ports, account: 6.1)
make migrate seed

# 3. All tests with coverage (about 2 minutes) -> eval/results/tests_run_<commit>.json
python eval/test_record.py      # expected: "tests": 205, "passed": 205, "failed": [], coverage 93.5
make lint                       # expected: All checks passed!

# 4. AI evaluations without a model (under 1 minute) -> eval/results/*.json
cd eval && python quality.py && python seeded_errors.py && python baselines.py && cd ..
python eval/delivered_only.py   # recount of Section 3.4 from saved judge labels -> eval/results/delivered_only.json

# 5. Non-functional tests
python perf/run_load.py         # 3 minutes  -> eval/results/load_nfr1.json   (p95 under 2000 ms)
python perf/step_load.py        # 5 minutes  -> eval/results/load_steps.json
(cd eval && python report_time.py)   # 14 minutes -> eval/results/report_time.json
make security                   # bandit and pip-audit -> eval/results/security_*.json

# 6. Check this document: every link resolves and every listed number matches its raw file
python eval/validation_check.py # expected: last line "all checks passed"

# 7. Needs Docker: failure drills and the full stack
(cd eval && python drills.py)   # -> eval/results/drills.json   (12 of 12)
python ops/verify_stack.py      # -> eval/results/verify_stack.json   (11 of 11)

# 8. Needs ANTHROPIC_API_KEY in .env and costs money: live evaluation and release gate
EVAL_SET=fresh2 make live-eval  # -> eval/results/live_eval_fresh2.json
python eval/release_gate.py     # -> eval/results/release_gate.json
```

### 6.3 What to expect when you re-run

* Steps 3, 4 and 6 are deterministic: the simulator has no randomness, so test counts and the quality figures
  should match this file exactly. Times will differ by machine.
* Step 5 depends on the machine. The targets (p95 under 2 s, all 10 burst reports delivered) should hold on
  any machine with 4 CPUs.
* Step 8 will **not** reproduce the saved numbers exactly: requests ask for "the last 7 days", so the sources
  differ on another day, and model output varies between runs. The saved runs keep their briefs, source
  snapshots and judge labels in [eval/results/][R] so that the figures in Section 3.4 can be recounted without
  a new run; step 6 does this recount.
* Scripts write to `eval/results/` and overwrite the file of the same name. The files of the 6 Dec run are
  kept apart in [eval/results/validation_2026-12-06/][V], described in its [README][V-readme].

### 6.4 What was verified on 6 December

Steps 1 to 6 were run on a clean copy of commit `8110922` in a Linux container, with PostgreSQL and Redis
installed from Ubuntu packages because Docker is not available there (`make services` was replaced by starting
the two local services). The tests, the quality scripts, the baselines and the security scans ran in a virtual
environment created that day. The three performance scripts (22 minutes together) ran in the environment
installed on 29 Nov from the same requirement files; the two package lists are saved side by side. Steps 7 and 8
were not run; their results in this file are the saved ones.

**Product commit and validation checkout.** `8110922` is the product commit: the code under `masader/` and the
tests under `tests/` that every result in this file was measured on. Five evaluation scripts were added after
it ([eval/baselines.py], [perf/step_load.py], [perf/sample_resources.py], [eval/validation_check.py] and, for
the recount of Section 3.4, [eval/delivered_only.py]), together with this file and the December raw results.
The pinned validation checkout of Section 6.2 is commit `5f583fd`. It contains `VALIDATION.md`, the five evaluation
scripts and the December raw results ([eval/results/validation_2026-12-06/][V]). Nothing under `masader/` or
`tests/` differs from `8110922`, which `git diff 8110922 5f583fd -- masader tests` shows by printing nothing. The
only change made after `5f583fd` is that its hash was written into this section and the checker's result file was
refreshed, because a commit cannot contain its own hash. Step 6 also checks the pinned commit.

---

## Where each part of the rubric is answered

| Rubric item | Marks | Section |
|---|---|---|
| Acceptance criteria and traceability | 1 | 1.1, 1.2 |
| Unit and integration tests | 2 | 2.1, 2.2, 2.5 |
| End-to-end and negative tests | 2 | 2.3, 2.4 |
| AI component evaluation | 2 | 3.1 to 3.7 |
| Non-functional testing | 1 | 4 |
| Interpretation of results and limitations | 1 | 2.6, 3.7, 5 |
| Reproducibility | 1 | 6 |

[V]: https://github.com/maryamrra90-create/masader/tree/main/eval/results/validation_2026-12-06
[V-readme]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/README.md
[V-tests]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/tests_run_8110922.json
[V-junit]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/junit.xml
[V-cov]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/coverage.json
[V-quality]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/quality.json
[V-seeded]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/seeded_errors.json
[V-base]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/baselines.json
[V-load]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/load_nfr1.json
[V-steps]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/load_steps.json
[V-burst]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/report_time.json
[V-res]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/resource_summary.json
[V-res-csv]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/resource_samples.csv
[V-res-steps]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/resource_summary_steps.json
[V-bandit]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/security_bandit.json
[V-audit]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/security_pip_audit.json
[V-env]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/environment.txt
[V-freeze]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/pip_freeze.txt
[V-deliv]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/validation_2026-12-06/delivered_only.json
[R]: https://github.com/maryamrra90-create/masader/tree/main/eval/results
[R-run1]: https://github.com/maryamrra90-create/masader/tree/main/eval/results/live_test_run1
[R-live]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/live_eval.json
[R-seeded]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/live_seeded_only/seeded_errors_live_seeded_only.json
[R-reserve]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/live_eval_reserve.json
[R-fresh]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/ai-1.2_fresh/live_eval_fresh.json
[R-fresh2]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/ai-1.3_fresh2/live_eval_fresh2.json
[R-gate11]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/ai-1.1_release_gate/release_gate.json
[R-gate13]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/ai-1.3_release_gate/release_gate.json
[R-verify]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/verify_stack.json
[R-verify-log]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/verify_stack.log
[R-compose]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/compose_stack.json
[R-restore]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/restore_drill.json
[R-drills]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/drills.json
[R-tracing]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/tracing.json
[R-tests-old]: https://github.com/maryamrra90-create/masader/blob/main/eval/results/tests_run_4f6c1e2.json
[CI]: https://github.com/maryamrra90-create/masader/actions/runs/46302332706
[T-unit]: https://github.com/maryamrra90-create/masader/tree/main/tests/unit
[T-int]: https://github.com/maryamrra90-create/masader/tree/main/tests/integration
[T-ai]: https://github.com/maryamrra90-create/masader/tree/main/tests/ai
[T-e2e]: https://github.com/maryamrra90-create/masader/tree/main/tests/e2e
[test_api.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/integration/test_api.py
[test_gateway.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/integration/test_gateway.py
[test_pipeline.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/integration/test_pipeline.py
[test_ingest_cli.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/integration/test_ingest_cli.py
[test_tracing.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/integration/test_tracing.py
[test_http_worker_flow.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/e2e/test_http_worker_flow.py
[test_eval_regression.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/ai/test_eval_regression.py
[test_rules_a15.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/unit/test_rules_a15.py
[test_answer_the_question.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/unit/test_answer_the_question.py
[test_relevance.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/unit/test_relevance.py
[test_simulator_and_schemas.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/unit/test_simulator_and_schemas.py
[test_providers.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/unit/test_providers.py
[test_connectors_settings_render.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/unit/test_connectors_settings_render.py
[test_text_and_redact.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/unit/test_text_and_redact.py
[test_dedup_corpus.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/unit/test_dedup_corpus.py
[test_openapi_contract.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/unit/test_openapi_contract.py
[test_release_gate_delivery.py]: https://github.com/maryamrra90-create/masader/blob/main/tests/unit/test_release_gate_delivery.py
[eval/test_record.py]: https://github.com/maryamrra90-create/masader/blob/main/eval/test_record.py
[eval/quality.py]: https://github.com/maryamrra90-create/masader/blob/main/eval/quality.py
[eval/seeded_errors.py]: https://github.com/maryamrra90-create/masader/blob/main/eval/seeded_errors.py
[eval/baselines.py]: https://github.com/maryamrra90-create/masader/blob/main/eval/baselines.py
[eval/cases_e3.py]: https://github.com/maryamrra90-create/masader/blob/main/eval/cases_e3.py
[eval/live_eval.py]: https://github.com/maryamrra90-create/masader/blob/main/eval/live_eval.py
[eval/freeze_sets.py]: https://github.com/maryamrra90-create/masader/blob/main/eval/freeze_sets.py
[eval/release_gate.py]: https://github.com/maryamrra90-create/masader/blob/main/eval/release_gate.py
[eval/report_time.py]: https://github.com/maryamrra90-create/masader/blob/main/eval/report_time.py
[eval/drills.py]: https://github.com/maryamrra90-create/masader/blob/main/eval/drills.py
[eval/validation_check.py]: https://github.com/maryamrra90-create/masader/blob/main/eval/validation_check.py
[eval/delivered_only.py]: https://github.com/maryamrra90-create/masader/blob/main/eval/delivered_only.py
[masader/connectors/]: https://github.com/maryamrra90-create/masader/tree/main/masader/connectors
[config/sources.yaml]: https://github.com/maryamrra90-create/masader/blob/main/config/sources.yaml
[perf/run_load.py]: https://github.com/maryamrra90-create/masader/blob/main/perf/run_load.py
[perf/step_load.py]: https://github.com/maryamrra90-create/masader/blob/main/perf/step_load.py
[perf/locustfile.py]: https://github.com/maryamrra90-create/masader/blob/main/perf/locustfile.py
[perf/sample_resources.py]: https://github.com/maryamrra90-create/masader/blob/main/perf/sample_resources.py
[ops/verify_stack.py]: https://github.com/maryamrra90-create/masader/blob/main/ops/verify_stack.py
[ops/backup.sh]: https://github.com/maryamrra90-create/masader/blob/main/ops/backup.sh
[ops/restore.sh]: https://github.com/maryamrra90-create/masader/blob/main/ops/restore.sh
[docs/deviations.md]: https://github.com/maryamrra90-create/masader/blob/main/docs/deviations.md
[docs/review_round_results.md]: https://github.com/maryamrra90-create/masader/blob/main/docs/review_round_results.md
[docs/declaration.md]: https://github.com/maryamrra90-create/masader/blob/main/docs/declaration.md
[human_scoring_protocol.md]: https://github.com/maryamrra90-create/masader/blob/main/docs/human_checks/human_scoring_protocol.md
[readme_trial_form.md]: https://github.com/maryamrra90-create/masader/blob/main/docs/human_checks/readme_trial_form.md
[invoice_check.md]: https://github.com/maryamrra90-create/masader/blob/main/docs/human_checks/invoice_check.md
[user_session_form.md]: https://github.com/maryamrra90-create/masader/blob/main/docs/human_checks/user_session_form.md
[pack]: https://github.com/maryamrra90-create/masader/tree/main/docs/human_checks/scoring_pack
[config/routing.yaml]: https://github.com/maryamrra90-create/masader/blob/main/config/routing.yaml
[config/active.yaml]: https://github.com/maryamrra90-create/masader/blob/main/config/active.yaml
[prompts]: https://github.com/maryamrra90-create/masader/tree/main/prompts
[evidence_rules.py]: https://github.com/maryamrra90-create/masader/blob/main/masader/rules/evidence_rules.py
[sim]: https://github.com/maryamrra90-create/masader/blob/main/masader/simulated/heuristics.py
[sets]: https://github.com/maryamrra90-create/masader/tree/main/eval/sets
[manifest.json]: https://github.com/maryamrra90-create/masader/blob/main/eval/sets/manifest.json
[fresh.csv]: https://github.com/maryamrra90-create/masader/blob/main/eval/sets/fresh.csv
[fresh2.csv]: https://github.com/maryamrra90-create/masader/blob/main/eval/sets/fresh2.csv
[sample]: https://github.com/maryamrra90-create/masader/tree/main/data/sample
[requirements.txt]: https://github.com/maryamrra90-create/masader/blob/main/requirements.txt
[requirements-dev.txt]: https://github.com/maryamrra90-create/masader/blob/main/requirements-dev.txt
