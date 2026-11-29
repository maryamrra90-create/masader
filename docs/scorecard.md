# Honest scorecard (29 November 2026, commit of this branch)

**Read this first.** The instructor's 100-point rubric with six oral-defence points is not among the files I
was given. The only weighted rubric in the course files is the proposal rubric (nine categories, 100%), so
the points below use those weights as an estimate by the author's AI assistant. They are not the
instructor's marks. Send the 100-point rubric and this table will be redone against its categories. The six
oral-defence points are left blank because only the student can earn them.

| Category (weight) | Estimate | Evidence (file or test) | What prevents full marks |
|---|---|---|---|
| Problem definition and significance (10) | 9 | Report §1–2; slide 2 | No interview or usage evidence from a real analyst |
| Requirements, users, use cases (10) | 9 | `docs/traceability.md` (FR1–FR14, NFR1–NFR12, each with a test) | Stage 2 requirements (web app, Arabic) are not built |
| AI justification and technical approach (10) | 7 | Report §3–4; `masader/rules/evidence_rules.py`; `tests/unit/test_relevance.py` | Only 39% of first-test sentences answered the question; the fix leaves half of held-out briefs empty |
| Production design (15) | 13 | `masader/pipeline/kit.py` (lease and fenced commit); `tests/e2e/`; 12 of 12 drills in `eval/results/drills.json` | Cross-language grouping still uses the hashing embedder (recall 0.20) |
| Deployment and scalability (10) | 6 | `docker-compose.yml`; CI/CD; release v1.0.0 image; `eval/results/load_nfr1.json` | No cloud host; availability and restore time not measured at production size; no classmate has yet started it from the README |
| Testing strategy (10) | 9 | `eval/results/tests_run_4f6c1e2.json`: 173 passed, 0 failed, 0 skipped, 93.5% coverage on PostgreSQL, Redis and real workers | Worker-subprocess code is not counted in coverage; load test used simulated call latency |
| MLOps and lifecycle (20) | 15 | Versioned prompts and rules (`config/`); frozen sets with SHA-256 manifest; `eval/release_gate.py`; rollback rehearsal passed | The release gate **failed** (2 of 12 checks) and ai-1.1 is not promoted; the gate was run once, on one day |
| Monitoring and evaluation (10) | 6 | `docs/review_round_results.md`; `eval/results/live_eval_reserve.json`; Prometheus, Grafana, Jaeger profile | M5 not met (74.6%) and not demonstrated on held-out data (16 sentences, lower bound 0.81); judge is a model; two-person scoring not done; spend not reconciled with the invoice |
| Privacy and responsible AI (5) | 4 | Report §8; redaction and refusal tests (67 security tests); `docs/declaration.md` | Declaration unsigned; demo still has a synthetic voice |
| **Total (100)** | **78** | | |
| Oral defence (6, in the instructor's rubric) | blank | `docs/human_checks/oral_defence_practice.md` | Earned by the student in the room |

## What would raise the estimate, in order of marks at risk

1. **Two-person scoring of the 16 held-out sentences** (about one hour). It settles whether judge v1 or v2
   is right and turns a model's opinion into the evidence the proposal promised.
2. **A cloud host** for the Compose stack with one availability and one restore drill.
3. **Thicker briefs:** more sources per topic and wider retrieval, then the release gate again.
4. **Classmate README trial** and the **six-minute demo in the student's voice**.

An A+ cannot honestly be promised on today's evidence: the main quality target is still not met, and the
candidate that fixes accuracy failed its own release gate. What the submission does well is show this
plainly, with the run that proves each number.
