# Validation appendix (29 November, kept as history)

**Superseded on 6 December 2026.** The Validation Deliverable in the format of the official brief is
[`VALIDATION.md`](https://github.com/maryamrra90-create/masader/blob/main/VALIDATION.md) in the repository root. It re-runs the tests and evaluations on the current code and
adds the baseline comparison. This folder holds the earlier 18-page report of 29 November and its evidence,
written when the validation work was handed in as an appendix to the Implementation Deliverable.

| File | What it is |
|---|---|
| `Masader_Validation_Report.pdf` | Validation report, 18 pages: the built system checked against the requirements and the ten success criteria (M1 to M10) fixed in the proposal |
| `evidence/rerun/` | Raw files of an independent re-run on a fresh machine: 173 tests passed, 0 failed, 0 skipped, 93.5% coverage; simulated quality checks, load test and burst test repeated |
| `evidence/recompute_headline_numbers.py` and its output | A recount of 56 numbers of the Implementation Report from the raw result files: 54 matched |

## Read this before the report: what changed after it was written

The validation was carried out on an earlier archive of the same day (`masader-source.zip` with SHA-256
`3aa6f00e…e500`). It was prepared with an AI assistant (Claude), not by an independent person. Since then:

1. **Its three reporting points were corrected** in the Implementation Report in this submission: the Wilson
   interval for 118 of 120 now reads 0.941–0.995; the simulated seeded-error figure 68 of 83 is marked as a
   historical run that the saved file no longer reproduces (the file now holds 105 of 109); and the M9 row now
   says the release gate was run once and did not pass. Section 3.3 of the validation report describes the
   report as it was before these corrections.
2. **The demo video** is now `Masader_Demo.mp4` (7 min 8 s, remade on 29 November with a recording of the live system) with an AI-generated voice, by the student's
   choice. Where the validation report lists "demonstration recorded in the student's own voice" as blank,
   read: replaced by a declared AI-narrated video; the live demonstration at the defence is still the
   student's.
3. **The declaration is signed** (typed signature on the student's instruction, 29 November 2026).
4. **A Docker stack check was added:** `ops/verify_stack.py`, 11 of 11 checks passed
   (`eval/results/verify_stack.log`).
5. The scoring protocol now says 16 sentences, matching the sheets.

Still blank, as the validation report says: two-person scoring, a classmate's start from the README, user
sessions, and the invoice check. Forms are in `docs/human_checks/`.
