# Contribution and AI-usage declaration

**Project:** Masader, implementation deliverable
**Team:** individual project. Mariam Alshamsi (MRA) is the sole project member, manager and owner. The
people who will use the system are users, not contributors.

## Individual contributions

| Member | Role | Contribution |
|--------|------|--------------|
| Mariam Alshamsi (MRA) | Project owner, manager and sole member | Conceived the project and its plan, and produced the Proposal (19 Oct 2026) and the Technical Architecture v1.2 (28 Oct 2026) with Claude's help (see below); set the requirements, targets and scope; directed the implementation; reviews and accepts the deliverables; decided that the demo video is narrated by an AI voice and approved it. |

## AI tools used

| Tool | Used by | What it was used for | How the output was checked |
|------|---------|----------------------|----------------------------|
| Claude (Anthropic), in the Claude app and through Claude Code | MRA, for the proposal, architecture, implementation, report and presentation | Helped draft the Proposal and the Technical Architecture from MRA's plan and the course brief. Generated most of the source code, tests, evaluation scripts, CI/CD and deployment files, and documentation from the Proposal and Architecture v1.2, under MRA's direction. Ran the tests, evaluations, security scans and the Compose stack and reported the measured results. Added the engineering tooling (CodeQL, Dependabot, Trivy, pre-commit, release workflow, documentation site, OpenTelemetry tracing) through reviewed pull requests. Wrote the narration script for the demo video. In the final round (28–29 Nov 2026) it audited the deliverables against the course syllabus, made the forecast check per clause (rules-1.2.0), made the low-evidence question count relevant items, froze the evaluation sets, built the live evaluation (`eval/live_eval.py` and its workflow, including the Claude Opus 5.5 judge) and drafted the presentation slides. | Every result in the report comes from a script in this repository that was actually run; raw outputs are in `eval/results/` with the commit id. 173 automated tests (unit, integration, AI-regression, end-to-end over real processes); CI on GitHub Actions passes on `main` (gitleaks, pre-commit, ruff, bandit, pip-audit, pytest with an 80% coverage floor, OpenAPI diff, image build, Trivy). Deviations are listed in `docs/deviations.md`. MRA reviews the deliverables. |
| Kokoro text-to-speech (open model `kokoro-v1.0`, American English voice `af_heart`, run locally) | MRA, for the demo video | **AI-generated voice** reading the narration of the submitted demo video `Masader_Demo.mp4` (7 min 8 s). It is not MRA's voice. MRA chose an AI narration on 29 Nov 2026 and asked for the video to be remade the same day. | The full narration text with times is in `docs/demo_v2/Masader_Demo_narration.md`; the video states on its first and last screen that the voice is AI-generated. |
| Kokoro text-to-speech (voice `bf_emma`) | MRA, for the second demo video | AI-generated voice of the second video (5 min 34 s, simulated model mode), which the submitted video replaces. | `perf/demo/narration/lines_6min.json` |
| Pico TTS (`pico2wave`, en-GB) | MRA, for the earlier demo video | Synthetic voice of the first video (`masader_demo_narrated.mp4`, 3 min 38 s), which was replaced. | Transcript in `demo/narration_transcript.md`. |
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
* The submitted demo video `Masader_Demo.mp4` (7 min 8 s) and the 14 presentation slides were produced by Claude
  at MRA's request, in the design and framing MRA chose. The narration is an **AI-generated voice** (Kokoro text-to-speech) reading a script written
  with Claude. It is not MRA's voice. The music is synthesised by a short script; no third-party track is used.
* What is a recording in the video: minutes 3:08 to 5:26 are a screen recording of the running system with real
  Claude models and live news feeds (`MODEL_MODE=live`), made in GitHub Actions run 46286379475 with the key
  stored as a repository secret (branch `demo-live-recording-r3`; raw capture on branch
  `demo-recording-output-46286379475`). The recording is cut, waits are sped up where a "Sped up" tag shows,
  and the stage lease was shortened from 300 s to 60 s so that the recovery after a killed worker fits on
  camera; the video says this on screen. Recorded spend of the two recording sessions: US$0.80.
  One shot is out of order: for the first 8 seconds of the demo the browser shows the request form already
  filled in, a real frame from later in the same recording. The role labels in the corner are an overlay; the
  recording was operated by a script, not by a human analyst.
* What is not a recording: the scenes before 3:08 are animations, and the example answers and the example brief
  in them are invented and marked "example" or "illustration". The people shown in the video and on slide 5 are
  drawings, not real users, and are labelled so. The statistics in the opening come from the sources cited in
  the proposal (GDELT, McKinsey 2012, Reuters Institute Digital News Report 2025, EBU and BBC 2025).
* What the video and slides leave out: at MRA's choice they show the measured results only. They do not show the
  proposal's target percentages, the release-check results or the status of the human checks. Those are in the
  report (Section 5 and Appendix G) and in `docs/review_round_results.md`, and nothing in the video or slides
  replaces them. The sentence scores shown were given by an AI judge (Claude Opus 5.5), which the video and
  slide 9 say. Details are in `docs/demo_v2/production_notes.md`.

Name: Mariam Alshamsi (student ID 26021253)        Date: 29 November 2026

Signed: Mariam Alshamsi (typed signature, entered on her instruction of 29 November 2026)

Open at the time of signing, and stated in the report: the quality scores come from an automated judge and
have not been scored by two people; no classmate has yet started the system from the README; recorded spend
has not been compared with the provider invoice.
