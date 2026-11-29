# Masader demo video and deck: production facts (final version)

Files in this folder
- `Masader_Demo.mp4`: the demo video, 7 min 8 s, 1920x1080, 30 fps, about -16 LUFS. Design: "The editor's red pen" (paper, black ink, red pen, yellow highlighter, stamps).
- `Masader_Presentation.pptx` and `.pdf`: the 14-slide deck in the same design. The slides are native, editable PowerPoint text and shapes with the fonts embedded in the file. The PDF is the reference for the intended look. The deck was checked in LibreOffice, not in Microsoft PowerPoint.
- `Masader_Demo_narration.md`: the full narration text with times.
- `source/deck_v3/` and `source/video_v3/`: sources and build scripts.
- `name_samples_v2/`: the four clips the owner chose the pronunciation from (clip 3 was chosen).
- `old_v2/`: the earlier dark-blue video and picture deck, kept for reference only.

What changed in this final version (at the owner's request)
- No calendar date is shown on screen or in the deck. Dates that are part of the recorded product screens (the request form, article dates in a brief) are unchanged, because they are the real output.
- The video and the deck show what the system achieved, as measured. They do not state any target percentage, do not compare results with a target, and do not show release-check or version-promotion status. That material stays in the written report, which is unchanged.
- The opening now starts with sourced statistics, then the vision, then the name and the concept.
- A new scene, "Follow one investigation", and small role labels in the live demo show who is acting (analyst, reviewer, tester, system). The people are drawings and are labelled as drawings. No real user, quote or usage number is shown or implied.
- The name is spoken "muh-SAA-der" (Kokoro phonemes `məsˈɑːdɚ`), in two places only (0:45 and 6:58).

How the story is framed
- Masader is presented as the proposal defines it: a general platform that turns a topic and questions into a report in which every sentence shows its source ("Any question. A report you can check.").
- The topic areas named in the proposal (company research, technology monitoring, economic analysis, product comparisons, current events) are shown. Only current events, with news sources, is marked "Built this semester" or "Built and tested". The other four are marked "Next step". Nothing claims they work today.
- Wording is plain English. "Stage", "lease", "commit" and "worker" are explained on screen where they appear.

Sources of the statistics in the opening (all taken from the project proposal's problem evidence)
- More than 100 languages of news, updated every 15 minutes: The GDELT Project.
- About 20% of working time spent searching for and gathering information (knowledge workers): McKinsey on Business Technology, No. 28, 2012.
- 58% of people across 48 markets worry about telling real from fake online: Reuters Institute Digital News Report 2025.
- 45% of AI answers about the news had at least one significant issue, and 31% had serious sourcing problems: European Broadcasting Union and BBC study, October 2025 (3,000+ answers, four AI assistants, 14 languages).

Measured figures shown, and where they come from
- 173 of 173 automated tests, 12 of 12 failure drills, 118 of 120 planted errors caught, 0 open high or critical security findings, 5 of 5 planted instructions blocked, live briefs in 12 to 51 s, read p95 11 ms with 50 users, average AI cost US$0.13 per brief: the report's evaluation section and `docs/review_round_results.md`.
- Run 1 (ai-1.2, run 46273754587): 25 of 26 sentences fully supported, 26 of 26 relevant, 3 of 8 questions answered; of the 5 empty briefs, 3 had no usable source, 2 were refused by the news search, 0 were emptied by the checking; feeds then widened from 2 to 18.
- Run 2 (ai-1.3, run 46283886217): 7 of 8 questions answered, 102 of 107 sentences fully supported, 103 of 107 relevant, 0 invented citations in either run.
- These sentence scores were given by an AI judge (Claude Opus 5.5). The video says so in the narration and on screen, and deck slide 9 says so under "How it was measured".
- Not shown in the video or deck, but in the report: the comparison with the proposal's targets, the release-check results, the human scoring status, and the other limits of the evaluation.

What is real in the video
- Minutes 3:08 to 5:26 are a screen recording of the running Masader stack (API, two Celery worker pools, beat, PostgreSQL with pgvector, Redis) with `MODEL_MODE=live`: real Claude models (Sonnet 5.5, Haiku 5.5) and live news feeds. Nothing in it is simulated or replayed.
- It was recorded in GitHub Actions, run 46286379475 on branch `demo-live-recording-r3` (code of candidate ai-1.3, PR 23 branch plus the recorder files in `perf/demo/live/` and `.github/workflows/demo-recording.yml`). The raw capture, event log, briefs and logs are on branch `demo-recording-output-46286379475`.
- Recorded spend of that session: US$0.4186 (pipeline calls only). An earlier session on the ai-1.2 code (run 46285220300) cost US$0.3818 and is not used in the video. Total for both: US$0.80, within the US$3 the owner approved. No new paid calls were made for this version.
- The session: 951 new items fetched (17 of 18 RSS feeds answered, Al-Monitor refused with HTTP 403; one of three GDELT queries refused twice with HTTP 429); three requests (Gulf airlines: delivered, 2 findings, 18 s, US$0.0662; oil prices and OPEC+: held for review, 6 of 24 assertions failed, 52 s, US$0.2867; India-Pakistan: delivered with no findings, 4 s, US$0.03); requester key refused on publish, reviewer key published; one more request during which the llm worker was killed with `kill -9` in the extract stage, extract ran twice, the report was delivered once (it had no findings).
- For the recording only, timers were shortened so the recovery fits on camera: stage lease 60 s instead of 300 s (LLM_TIMEOUT_S=40, STAGE_DEADLINE_MARGIN_S=6, STAGE_SOFT_LIMIT_S=50, CANCEL_WAIT_S=5, STAGE_HARD_LIMIT_S=58, STAGE_LEASE_S=60, VISIBILITY_TIMEOUT_S=90, REAPER_S=5). The video says this on screen.
- Waits are sped up where a "Sped up" tag shows; some moments are held still for the narration. The recording is cut, not continuous.
- One shot is out of order: in the first 8 seconds of the demo, the browser window shows the request form already filled with the Gulf airlines question. That is a real frame from 5 min 3 s into the same recording. It replaces the empty form, whose built-in sample text is about a different topic.
- The role labels in the corner of the demo ("The analyst · drawing" and so on) are an overlay added in editing. The person who operated the recording was a script, not a human analyst.

What is not a recording
- The scenes before 3:08 are animations. The example answers and the example brief in them (a central bank question) are invented and are marked "example" or "illustration" on screen.
- Two exceptions use real material: the finding shown at 1:53 is a real screenshot from the recording, and the investigation scene at 2:46 shows the real question, the real item count (951) and the two real findings of the recorded Gulf airlines brief, laid out as a drawing.
- The people shown in the video and on deck slide 5 are drawings, not real users. The last screen of the video and the deck say so.

AI and tools used
- Narration: Kokoro text-to-speech (`kokoro-v1.0`, voice `af_heart`, American English, run locally with `kokoro-onnx`). AI-generated voice, disclosed in the footer of every scene and on the last screen.
- Script, animation (HTML, CSS, GSAP 3, rendered frame by frame with Playwright and Chrome), drawings, editing and the deck: produced with Claude (Claude Code).
- Deck: slides are laid out in HTML, then converted to native PowerPoint objects with python-pptx (`source/deck_v3/extract.js`, `build.py`).
- Music: synthesised with a short numpy script (`music2.py`); no samples and no third-party track.
- Screen capture: Xvfb, Chrome, xterm with tmux, ffmpeg x11grab, xdotool. Assembly: ffmpeg.
- Fonts (all SIL Open Font License): Playfair Display, Newsreader, IBM Plex Mono, IBM Plex Sans Arabic, Archivo, Caveat.
- The demo shows a publisher's own article page (gadgetsmagazine.com.ph) for about three seconds, as opened by the source link.
