# Raw files of the validation re-run, 6 December 2026

These files were produced on 6 December 2026 by running the scripts of this repository on a clean copy of
commit `8110922`. They are the evidence behind every result marked "6 Dec" in
[VALIDATION.md](../../../VALIDATION.md). The older files one folder up are earlier runs and were not changed.
The machine, the service versions and the two Python environments are described in `environment.txt`.
No model was called: `MODEL_MODE=simulated`.

| File | Produced by | What it holds |
|---|---|---|
| `tests_run_8110922.json` | `python eval/test_record.py` | Tests run, passed, failed and skipped, by suite, and line coverage |
| `junit.xml` | the same run | Every test with its name, result and time |
| `coverage.json` | the same run | Line coverage of every file of the `masader` package |
| `lint.log` | `make lint` | ruff output |
| `quality.json` | `python eval/quality.py` | Duplicate grouping, the 20 rule cases, the 8 clarification cases, the injection case |
| `seeded_errors.json` | `python eval/seeded_errors.py` | Seeded-error detection with the rules and the simulated lexical check, every sentence listed |
| `baselines.json` | `python eval/baselines.py` | Simple baselines for grouping and for the validator, and rules-only figures counted from the saved live runs |
| `load_nfr1.json` | `python perf/run_load.py` | Read load: 50 users for 3 minutes |
| `load_steps.json` | `python perf/step_load.py` | Read throughput at 50, 100, 200, 400 and 800 users |
| `report_time.json` | `python eval/report_time.py` | Burst of 10 report requests on real workers, without and with simulated model latency |
| `resource_samples.csv`, `resource_summary.json` | `python perf/sample_resources.py` | Memory and CPU of the processes every 5 s during the end of the load test and the whole burst test, and the peaks |
| `resource_samples_steps.csv`, `resource_summary_steps.json` | the same script | The same during the stepped load |
| `security_bandit.json` | `bandit -r masader -f json` | Static analysis findings (none) |
| `security_pip_audit.json` | `pip-audit -r requirements.txt -f json` | Known vulnerabilities in dependencies (none) |
| `pip_freeze.txt`, `pip_freeze_29nov_environment.txt` | `pip freeze` | The installed packages of the two environments |
| `environment.txt` | written by hand | Machine, versions, which environment ran which script, who ran it |
| `delivered_only.json` | `python eval/delivered_only.py` | Support, relevance and useful sentences counted on delivered briefs only and on all scored briefs, from the saved judge labels of the eight candidate runs. Added later on 6 Dec for the correction of Section 3.4; it reads only saved files |
| `numbers_check.json` | `python eval/validation_check.py` | Result of checking VALIDATION.md: links, frozen-set hashes, and each figure counted again from its raw file |

Not in this folder, because they need Docker or a paid model key and were not repeated: the failure drills,
the Docker stack check, the restore drill and all live model runs. Their saved files are one folder up.
