"""Run the whole test suite (unit, integration with PostgreSQL and Redis, end-to-end with real Celery worker
processes) with coverage, and record the result as a new file next to the historical ones:

    python eval/test_record.py        # -> eval/results/tests_run_<commit>.json

Nothing is overwritten: each run is labelled with its commit, time and environment. Failures, errors and
skipped tests are listed by name.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET  # nosec B405 - parses the JUnit file pytest just wrote
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import RESULTS, environment  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def main() -> dict:
    tmp = Path(tempfile.mkdtemp())
    junit, cov = tmp / "junit.xml", tmp / "cov.json"
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={junit}", "--cov=masader",
           f"--cov-report=json:{cov}", "-rs"]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    suites: dict[str, dict] = {}
    failed, skipped = [], []
    for case in ET.parse(junit).getroot().iter("testcase"):  # nosec B314
        name = f"{case.get('classname')}::{case.get('name')}"
        suite = (case.get("classname") or "").split(".")[1] if "." in (case.get("classname") or "") else "other"
        s = suites.setdefault(suite, {"tests": 0, "passed": 0})
        s["tests"] += 1
        if case.find("failure") is not None or case.find("error") is not None:
            failed.append(name)
        elif case.find("skipped") is not None:
            skipped.append({"test": name, "reason": (case.find("skipped").get("message") or "")[:200]})
        else:
            s["passed"] += 1
    total = json.loads(cov.read_text())["totals"]["percent_covered"] if cov.exists() else None
    env = environment()
    out = {"environment": env, "command": " ".join(cmd[1:]), "services": "PostgreSQL 16 + pgvector, Redis 7, real Celery workers (e2e)",
           "tests": sum(s["tests"] for s in suites.values()), "passed": sum(s["passed"] for s in suites.values()),
           "failed": failed, "skipped": skipped, "by_suite": suites, "line_coverage_pct": round(total, 1) if total else None,
           "exit_code": r.returncode, "summary_line": (r.stdout.strip().splitlines() or [""])[-1]}
    p = RESULTS / f"tests_run_{env['git_commit']}.json"
    p.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("tests", "passed", "failed", "skipped", "line_coverage_pct", "summary_line")}, indent=1))
    return out


if __name__ == "__main__":
    main()
