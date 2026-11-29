# Live seeded-error test on the final code (29 Nov 2026)

GitHub Actions run 46239964442, commit a7afed2: the seeded-error test alone with the Claude Haiku 5.5 support
check, after the harness was made to apply the sentence-level attribution exactly as the pipeline does
(rules-1.3.0). The seeded part of the final-test run (`../seeded_errors_live.json`) used a harness that did not,
so its good-sentence false blocks (19/28) were an artefact of the harness. This is the reported seeded result.
