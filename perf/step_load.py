"""Read throughput in steps: the same Locust user as the NFR1 test (perf/locustfile.py, 1-3 s think time) with
50, 100, 200, 400 and 800 users for 60 s each, to see how many requests per second the API answers and
where the p95 response time leaves the 2 s target. The API (2 Uvicorn workers), PostgreSQL, Redis and the
load generator share one machine, so the highest step also measures the load generator itself.

Run: python perf/step_load.py [users ...]     Writes eval/results/load_steps.json.
"""
import csv
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "eval"))
from common import HORMUZ, client_and_key, prepare, run_report, save  # noqa: E402

STEPS, DURATION, PORT = [50, 100, 200, 400, 800], "60s", 8767


def main(steps: list[int]) -> dict:
    prepare()
    client, key = client_and_key()
    ids = [run_report(client, key, dict(HORMUZ, questions=[HORMUZ["questions"][0] + f" (steps {i})"], purpose="eval"))
           for i in range(5)]
    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    api = subprocess.Popen([sys.executable, "-m", "uvicorn", "masader.api.app:app", "--port", str(PORT), "--workers", "2",
                            "--log-level", "warning"], cwd=ROOT, env=env, start_new_session=True)
    out = ROOT / "eval" / "results" / "load"
    out.mkdir(parents=True, exist_ok=True)
    results = []
    try:
        for _ in range(100):
            try:
                if httpx.get(f"http://127.0.0.1:{PORT}/readyz").status_code == 200:
                    break
            except httpx.HTTPError:
                time.sleep(0.2)
        for users in steps:
            prefix = out / f"steps_{users}"
            subprocess.run([sys.executable, "-m", "locust", "-f", str(ROOT / "perf" / "locustfile.py"), "--headless",
                            "-u", str(users), "-r", str(max(10, users // 5)), "-t", DURATION, "--host", f"http://127.0.0.1:{PORT}",
                            "--csv", str(prefix), "--only-summary"], env={**env, "LOAD_API_KEY": key,
                            "LOAD_REPORT_IDS": ",".join(ids)}, check=False)
            agg = next(r for r in csv.DictReader(open(f"{prefix}_stats.csv")) if r["Name"] == "Aggregated")
            results.append({"users": users, "requests": int(agg["Request Count"]), "failures": int(agg["Failure Count"]),
                            "requests_per_s": round(float(agg["Requests/s"]), 1), "p50_ms": float(agg["50%"]),
                            "p95_ms": float(agg["95%"]), "p99_ms": float(agg["99%"]), "max_ms": round(float(agg["Max Response Time"]))})
            print(results[-1])
    finally:
        os.killpg(api.pid, signal.SIGTERM)
        api.wait(20)
    res = {"what": "read throughput in steps: Locust users with 1-3 s think time, 60 s per step, API with 2 Uvicorn "
                   "workers; API, database and load generator on the same host",
           "target": "p95 < 2000 ms and no failures (NFR1 asks this at 50 users)", "duration_per_step": DURATION,
           "steps": results,
           "highest_step_within_target": max((r["users"] for r in results if r["p95_ms"] < 2000 and r["failures"] == 0), default=None)}
    save("load_steps", res)
    return res


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or STEPS)
