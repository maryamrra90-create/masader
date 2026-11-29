# Six-minute demo script for the live demonstration

> Update, 29 Nov 2026: the student chose an AI-narrated recording for the submitted video (`Masader_Demo.mp4`,
> made with `perf/demo/record_6min.js`). This script stays as the practice plan for the **live** demonstration at
> the defence, which carries 4 points and must be done in person.

The earlier video (`masader_demo_narrated.mp4`, 3:38) uses a synthetic voice reading a written script. The
course guideline asks for about 5 to 10 minutes, and demonstration and defence carry 10 points. This version is
recorded by you, in your own words. The lines under "Say" are **notes to speak from, not a text to read out**.
Say each point the way you would explain it to the jury.

**Before recording (about 15 minutes):**
* Start the stack: `make services migrate seed`, then `make run`, `make worker` and `make beat` in three terminals.
* Create a key with `python -m masader.cli key create "Demo" demo@example.org admin` and keep it off screen.
* Open three things:
  * the browser at http://127.0.0.1:8000;
  * `eval/results/live_reserve/brief_<id>.html` (or any reserved-request brief) with one of its source articles;
  * the file `eval/results/live/assertions_rep_iqqsyprxuhzn.json` (the EE11 brief from the first final test).
* Use a screen recorder with your microphone, for example the macOS screenshot tool, OBS or Teams. Zoom the
  terminal to 125%. Close any window that shows `.env`.

| Time | Show | Say (in your own words) |
|------|------|-------------------------|
| 0:00–0:40 | Title slide and `docs/architecture.png` | The problem: analysts need short briefs on recent events where every sentence can be traced to a source. What Masader does: question in, brief out, every finding labelled and linked. Say that what follows is the real system with real Claude calls. |
| 0:40–1:40 | Browser: paste the key and type a request (for example "Relations between Iran and the Gulf Arab states, last 7 days"). Answer the clarification question. Watch the stage counter go from 1 to 8. | What the planner checks before spending money. The eight stages and why each one is separate: collect, dedup, extract, verify, label, write, validate, render. The cheap stages run on CPU workers and the model stages on a separate queue. |
| 1:40–2:50 | Open the delivered brief. Pick **one sentence**. Click its source, find the passage in the original article, and read both aloud. | This is the core of the project. The sentence says only what the passage says, and the label (single source, corroborated or disputed) comes from counting independent origins, not outlets. Point at the publisher and the date. If the sentence uses the publication date, say that it is the date of the report, not of the event. |
| 2:50–4:10 | Terminal: `pytest -q tests/e2e -k killed -s` (or show `eval/results/drills.json`). While it runs, show `masader/pipeline/kit.py` lines 70–100. | What happens when a worker dies mid-stage: the test kills the worker with SIGKILL, the lease expires, the reaper sets the stage back to pending and another worker takes it. **Why the retry cannot commit the same stage twice:** a stage commits with an UPDATE that only matches if this worker still owns the lease (`lease_owner = me AND status = 'running'`). The killed worker's lease has gone, so even if it woke up, its commit would match 0 rows and be thrown away. Exactly one commit per stage. |
| 4:10–5:20 | Show the EE11 sentence: "Markets and restaurants in Riyadh remain busy despite Houthi strikes." Then the passage, which only says "the strikes". Then `docs/deviations.md` D-29 and the reserved-request numbers. | A real quality miss: the writer added who carried out the strikes, which the source never said. A reader could not tell it was invented. What you learned: checking numbers and citations is not enough; actors, dates and hedges must be checked too. What you changed: the writer now sees the passages, the validator blocks names, dates and dropped hedges that are not in the source, and the judge sees publisher and date separately. Give the before-and-after numbers honestly, including how many correct sentences the stricter validator now blocks. |
| 5:20–6:00 | `README.md` "Live evaluation" table | What is met and what is not (the 90% target, cloud hosting), and what you would do next. Close. |

**After recording:** save it as `Masader_Demo_MRA.mp4` in the project folder (`implementation/`). It replaces
`masader_demo_narrated.mp4` in the submission zip. Tell Claude when it is there, and the zip and declaration
will be updated.
