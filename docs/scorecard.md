# Honest scorecard against the instructor's 100-point rubric

Written on 29 November 2026 for the code on `main` after pull request 16. The points are an estimate by the
author's AI assistant, not the instructor's marks. Category 7 is left blank because only the student can
earn it in the room. Every number is traced in `docs/review_round_results.md`.

**Estimate: 79 of the 90 points that can be judged from the files. The last 10 depend on the live defence.**

## 1. Alignment with proposal and architecture (15) — estimate 14

| Sub-point | Est. | Evidence | What blocks full marks |
|---|---|---|---|
| Proposed functional requirements implemented (6) | 5 | `docs/traceability.md`: FR1–FR14 each with a test; report §2 | Stage 2 items (web app, Arabic output) not built; quality target M5 not met |
| Consistent with the architecture or justified improvements (4) | 4 | Report §3 with the updated diagram (Figure 1, `docs/architecture.png`) | none found |
| Traceability between proposed and implemented (3) | 3 | `docs/traceability.md`; report Appendix B | none found |
| Transparent deviations and missing features (2) | 2 | `docs/deviations.md`: 32 deviations with reason and cost; "Results that miss their targets" | none found |

## 2. Functional completeness and correctness (20) — estimate 16

| Sub-point | Est. | Evidence | What blocks full marks |
|---|---|---|---|
| Core functions operate correctly (8) | 6 | Live runs with Claude and real sources: 10 of 10 and 6 of 6 briefs delivered, 0 invented citations | Briefs are thin: on held-out requests 3 of 6 were empty and 10 of 16 sentences answered the question; first test 74.6% supported |
| End-to-end workflows (5) | 4 | `tests/e2e/` over real Uvicorn, Celery and beat; `eval/results/live_reserve/` | No run on a cloud host; no run by another person yet |
| Correct behaviour under different inputs (4) | 3 | Clarification cases 8 of 8 (re-test); input policy and refusal tests | Validator removed 14 of 16 correct sentences on validation requests; clarification result is a re-test, not independent |
| Errors and exceptional cases (3) | 3 | 12 of 12 failure drills (`eval/results/drills.json`): worker kill, database stop, provider outage, budget cap | none found |

## 3. Code quality and engineering practices (20) — estimate 17

| Sub-point | Est. | Evidence | What blocks full marks |
|---|---|---|---|
| Readability, consistency, organisation (5) | 4 | ruff clean; one stage protocol; typed code | Some long functions in the evaluation scripts; the student must be able to read any file aloud |
| Modularity and maintainability (5) | 4 | `masader/pipeline/kit.py`, gateway, rules and stages are separate modules; versioned prompts and rules in `config/` | The outlet SQL fragment is embedded in three queries; `pipeline/tasks.py` is only covered through subprocess tests |
| Error handling, logging, validation (4) | 4 | Gateway retry, repair, fallback; schema validation; structured logs and traces | none found |
| Secure configuration and dependencies (3) | 3 | Pinned requirements; no secrets (gitleaks on full history); pip-audit, bandit, Trivy, CodeQL in CI | none found |
| Version control and practices (3) | 2 | Pull requests with CI gates; release v1.0.0 with SBOM | The repository reached GitHub late and most commits are AI-authored, so the history shows little of the student's own steps |

## 4. Architecture, integration and technical decisions (10) — estimate 9

| Sub-point | Est. | Evidence | What blocks full marks |
|---|---|---|---|
| Integration and interfaces (4) | 4 | API, Celery stages, gateway, PostgreSQL with pgvector, Redis; OpenAPI contract check | none found |
| Technologies and design patterns (3) | 3 | Lease and fenced commit; budget reservation; independent support check | The rubric warns about complexity: be ready to say why eight stages and two worker pools are needed |
| Justified decisions and trade-offs (3) | 2 | ADRs; `docs/deviations.md`; report §4 | The hashing embedder (cross-language recall 0.20) and the unpromoted candidate left on main are trade-offs that need a spoken defence |

## 5. Testing, validation and performance (15) — estimate 14

| Sub-point | Est. | Evidence | What blocks full marks |
|---|---|---|---|
| Unit and integration tests (5) | 5 | 173 passed, 0 failed, 0 skipped, 93.5% coverage (`eval/results/tests_run_4f6c1e2.json`); CI green | none found |
| End-to-end and failure-case tests (4) | 4 | `tests/e2e/`; drills; injection and XML-bomb tests | none found |
| Quantitative evaluation (4) | 3 | Frozen sets, held-out run, confidence intervals, release gate | Labels come from a model judge; two-person scoring not done; held-out sample is 16 sentences |
| Interpretation and limitations (2) | 2 | Report §5.4 and §8; failed release gate reported | none found |

## 6. Reproducibility, deployment and documentation (10) — estimate 9

| Sub-point | Est. | Evidence | What blocks full marks |
|---|---|---|---|
| Setup and execution instructions (4) | 3 | `README.md`: install, configure, run, tests, examples, troubleshooting | Nobody outside the project has yet started it from the README alone |
| Deployment and configuration reproducibility (3) | 3 | Dockerfile, Compose, pinned versions, `.env.example`, published image; `ops/verify_stack.py` passed 11 of 11 checks on the Docker stack (`eval/results/verify_stack.log`) | No cloud host (the brief asks for this only "where relevant") |
| Technical documentation (3) | 3 | Report (15 pages plus appendices), API reference, architecture, toolchain | none found |

## 7. Demonstration, understanding and technical defence (10) — blank

| Sub-point | Est. | Material | What the student must do |
|---|---|---|---|
| Live demonstration (4) | blank | `docs/human_checks/demo_script_6min.md` | Run it live once before the day; have the recorded video as backup |
| Explain code, architecture, decisions (3) | blank | `docs/human_checks/oral_defence_practice.md` | Practise the six questions aloud, twice |
| Answer questions, diagnose, show ownership (3) | blank | same file, follow-up questions | Be able to open a file and change one line when asked |

## Submission checklist (8 items)

| Item | In the ZIP | Note |
|---|---|---|
| Source code repository | yes, `masader-source.zip` and GitHub | |
| Implementation report | yes | Body is 15 pages; detail moved to Appendices C to G |
| Updated architecture diagram | yes, `architecture.png` and report Figure 1 | |
| Proposal-to-implementation matrix | yes, `traceability.md` and report Appendix B | |
| README and setup instructions | yes, `README.md` | |
| Testing and evaluation evidence | yes, `review_round_results.md` and `eval/results/` in the source | |
| Demonstration video, about 5 to 10 minutes | yes, `Masader_Demo.mp4`, 5 min 21 s | AI-generated voice at the student's choice, declared. Minutes 1:32 to 3:51 are a recording of the system with real Claude models and live feeds; the other scenes are animations |
| Contribution and AI usage declaration | yes, `declaration.md` | Typed signature entered on the student's instruction |

## Highest-value remaining actions

1. Rehearse the live demonstration yourself with `docs/human_checks/demo_script_6min.md` (4 points; the recorded video cannot earn them).
2. Practise the defence (6 points for explaining and answering).
3. Two-person scoring of the 16 held-out sentences (about 1 point in category 5, and it protects category 2).
4. Classmate start from the README (1 point in category 6).
