# Contribution and AI-usage declaration

**Project:** Masader, implementation deliverable
**Team:** individual project. Mariam Alshamsi (MRA) is the sole project member, manager and owner. The
people who will use the system are users, not contributors.

## Individual contributions

| Member | Role | Contribution |
|--------|------|--------------|
| Mariam Alshamsi (MRA) | Project owner, manager and sole member | Conceived the project and its plan, and produced the Proposal (19 Oct 2026) and the Technical Architecture v1.2 (28 Oct 2026) with Claude's help (see below); set the requirements, targets and scope; directed the implementation; reviews and accepts the deliverables; records the demo video. |

## AI tools used

| Tool | Used by | What it was used for | How the output was checked |
|------|---------|----------------------|----------------------------|
| Claude (Anthropic), in the Claude app and through Claude Code | MRA, for the proposal, architecture, implementation, report and presentation | Helped draft the Proposal and the Technical Architecture from MRA's plan and the course brief. Generated most of the source code, tests, evaluation scripts, CI/CD and deployment files, and documentation from the Proposal and Architecture v1.2, under MRA's direction. Ran the tests, evaluations, security scans and the Compose stack and reported the measured results. Added the engineering tooling (CodeQL, Dependabot, Trivy, pre-commit, release workflow, documentation site, OpenTelemetry tracing) through reviewed pull requests. Wrote the narration script for the demo video. In the final round (28–29 Nov 2026) it audited the deliverables against the course syllabus, made the forecast check per clause (rules-1.2.0), made the low-evidence question count relevant items, froze the evaluation sets, built the live evaluation (`eval/live_eval.py` and its workflow, including the Claude Opus 5.5 judge) and drafted the presentation slides. | Every result in the report comes from a script in this repository that was actually run; raw outputs are in `eval/results/` with the commit id. 165 automated tests (unit, integration, AI-regression, end-to-end over real processes); CI on GitHub Actions passes on `main` (gitleaks, pre-commit, ruff, bandit, pip-audit, pytest with an 80% coverage floor, OpenAPI diff, image build, Trivy). Deviations are listed in `docs/deviations.md`. MRA reviews the deliverables. |
| Pico TTS (`pico2wave`, en-GB) | MRA, for the demo video | Synthetic voice reading the narration in `masader_demo_narrated.mp4`. It is not MRA's voice. | Transcript published in `demo/narration_transcript.md`. |
| Claude Opus 5.5 (Anthropic), as an evaluation judge | the live evaluation (`eval/live_eval.py`) | Labels each cited sentence of the live briefs supported / partly / not supported / no citation against its cited passages. | The judge is a model, not a person: its labels and reasons are saved in `eval/results/live/scoring_sheet.csv` in the pilot format so a person can re-score them. |
| ChatGPT (OpenAI) | MRA | Reviewed the finished submission on 29 Nov 2026 and gave written feedback on four things: how the results were reported, brief quality, the demo length, and the engineering and budget claims. MRA passed the feedback to Claude. Claude checked each point against the saved results and made the changes recorded as D-29 and D-30. ChatGPT did not write any of the code, text or results in the submission. | Each point was checked against the saved results in `eval/results/` before it was acted on. |
| Other AI tools | MRA | None besides those listed above (no Copilot or Gemini). | — |

## Statement on AI-generated content

* The Masader system itself uses AI models at run time (planner, extractor, verifier, writer, splitter,
  support check). By default they are answered by a **deterministic heuristic simulator**, and the simulated
  results are labelled as such wherever they appear. The live results in the report (Section 5, "Live
  evaluation") are real Claude outputs on real sources, produced by `eval/live_eval.py` in GitHub Actions on
  29 Nov 2026; the briefs, per-sentence validator results and judge labels are in `eval/results/live/`.
* The quality score of the live briefs comes from an automated judge (Claude Opus 5.5), not from the two
  human reviewers the proposal planned; this is stated wherever the score appears.
* No measurement in the report was invented or estimated without saying so. Cost figures are recorded
  spend: the provider's token counts for each call priced at list prices. They were not checked against the
  provider's invoice.
* No credentials are included in the repository.
* The demo videos were recorded automatically from the running system with a script
  (`perf/demo/record_demo.js`, `perf/demo/record_narrated.js`). The narration in `masader_demo_narrated.mp4` is a
  **synthetic text-to-speech voice** (Pico TTS) reading a script written with Claude; it is not MRA's voice.

Name: Mariam Alshamsi (student ID 26021253)        Date: ____________

Signed: ______________________ (to be signed by Mariam Alshamsi; left blank on her instruction of 29 Nov 2026 until the final results are verified)
