# Masader demo video and deck: production facts (29 Nov 2026)

Files in this folder
- `Masader_Demo.mp4`: the new demo video, 5 min 21 s, 1920x1080, 30 fps.
- `Masader_Presentation.pptx` and `.pdf`: the new 13-slide deck (slides are rendered pictures with speaker notes; edit the text in `source/deck/deck.html` and rebuild).
- `Masader_Demo_narration.md`: the full narration text with times.
- `source/`: scene and slide sources and the build scripts.

What is real in the video
- Minutes 1:32 to 3:51 are a screen recording of the running Masader stack (API, two Celery worker pools, beat, PostgreSQL with pgvector, Redis) with `MODEL_MODE=live`: real Claude models (Sonnet 5.5, Haiku 5.5) and live news feeds. Nothing in it is simulated or replayed.
- It was recorded in GitHub Actions, run 46286379475 on branch `demo-live-recording-r3` (code of candidate ai-1.3, PR 23 branch plus the recorder files in `perf/demo/live/` and `.github/workflows/demo-recording.yml`). The raw capture, event log, briefs and logs are on branch `demo-recording-output-46286379475`.
- Recorded spend of that session: US$0.4186 (pipeline calls only). An earlier session on the ai-1.2 code (run 46285220300, output on branch `demo-recording-output`) cost US$0.3818 and is not used in the video. Total for both: US$0.80, within the US$3 the owner approved.
- The session: 951 new items fetched (17 of 18 RSS feeds answered, Al-Monitor refused with HTTP 403; one of three GDELT queries refused twice with HTTP 429); three requests (Gulf airlines: delivered, 2 findings, 18 s, US$0.0662; oil prices and OPEC+: held for review, 6 of 24 assertions failed, 52 s, US$0.2867; India-Pakistan: delivered with no findings, 4 s, US$0.03); requester key refused on publish, reviewer key published; one more request during which the llm worker was killed with `kill -9` in the extract stage, extract ran twice, the report was delivered once (it had no findings).
- For the recording only, timers were shortened so the recovery fits on camera: stage lease 60 s instead of 300 s (LLM_TIMEOUT_S=40, STAGE_DEADLINE_MARGIN_S=6, STAGE_SOFT_LIMIT_S=50, CANCEL_WAIT_S=5, STAGE_HARD_LIMIT_S=58, STAGE_LEASE_S=60, VISIBILITY_TIMEOUT_S=90, REAPER_S=5). The video says this on screen.
- Waits are sped up where a "time-lapse" tag shows; some moments are held still for the narration. The recording is cut, not continuous.

What is not a recording
- The opening, "who it is for" and "how it works" scenes are animations; the example brief in them is marked "illustration".
- The results scene shows figures from `docs/review_round_results.md` (runs 46273754587 and 46283886217) and the release check of run 46286401046 (not passed, 9 of 13 checks).

AI and tools used
- Narration: Kokoro text-to-speech (`kokoro-v1.0`, voice `af_heart`, American English, run locally with `kokoro-onnx`). AI-generated voice, disclosed on the first and last screen.
- Script, animation (HTML, CSS, GSAP 3, rendered frame by frame with Playwright and Chrome), editing and the deck: produced with Claude (Claude Code).
- Music: synthesised with a short numpy script (`source/video/music2.py`); no samples and no third-party track.
- Screen capture: Xvfb, Chrome, xterm with tmux, ffmpeg x11grab, xdotool. Assembly: ffmpeg.
- Fonts: Archivo, IBM Plex Sans, Mono and Sans Arabic, Newsreader (all SIL Open Font License).
- The demo shows a publisher's own article page (gadgetsmagazine.com.ph) for about three seconds, as opened by the source link.
