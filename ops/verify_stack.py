"""Verify the Docker Compose stack end to end and save a log.

Starts the stack from compose.yaml, waits until every core service is healthy, then walks one request
through the public interface: submit -> eight stages -> delivered brief -> a finding with its cited passage
-> reviewer publication -> public page. Model calls are whatever MODEL_MODE in .env says (simulated unless
a key is configured); the log states which. Nothing here uses or prints a provider key.

Run:  python ops/verify_stack.py            (needs Docker and a .env copied from .env.example)
Writes eval/results/verify_stack.json and eval/results/verify_stack.log.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "eval" / "results"
BASE = "http://127.0.0.1:8000"
CORE = ["postgres", "redis", "api", "worker-llm", "worker-cpu"]
LOG: list[str] = []
T0 = time.time()


def log(msg: str) -> None:
    line = f"[{time.time() - T0:6.1f} s] {msg}"
    LOG.append(line)
    print(line, flush=True)


def sh(*args: str, timeout: int = 600) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=timeout)


def http(method: str, path: str, key: str | None = None, body: dict | None = None) -> tuple[int, object]:
    headers = {"Content-Type": "application/json", "Idempotency-Key": f"verify-{time.time_ns()}"}
    if key:
        headers["X-API-Key"] = key
    req = urllib.request.Request(BASE + path, method=method, headers=headers,
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:  # nosec B310 - fixed local http URL
            raw = r.read().decode()
            code = r.status
    except urllib.error.HTTPError as e:
        raw, code = e.read().decode(), e.code
    try:
        return code, json.loads(raw)
    except ValueError:
        return code, raw


def make_key(name: str, role: str) -> str:
    r = sh("docker", "compose", "exec", "-T", "api", "masader", "key", "create", name, f"{role}@example.org", role)
    return json.loads(r.stdout.strip().splitlines()[-1])["api_key"]


def main() -> int:
    checks: dict[str, bool] = {}
    result: dict = {"what": "docker compose up -d, then one request from submission to reviewer publication",
                    "at": datetime.now(UTC).isoformat(timespec="seconds"),
                    "commit": sh("git", "rev-parse", "--short", "HEAD").stdout.strip(), "checks": checks}
    log("docker compose up -d")
    up = sh("docker", "compose", "up", "-d", timeout=900)
    checks["compose up exited 0"] = up.returncode == 0
    if up.returncode != 0:
        log(up.stderr[-800:])

    healthy: dict[str, str] = {}
    end = time.time() + 240
    while time.time() < end:
        ps = sh("docker", "compose", "ps", "--format", "json").stdout
        rows = [json.loads(x) for x in ps.splitlines() if x.strip().startswith("{")]
        healthy = {r["Service"]: (r.get("Health") or r.get("State", "")) for r in rows}
        if all(healthy.get(s) == "healthy" for s in CORE):
            break
        time.sleep(3)
    result["services"] = healthy
    checks["core services healthy"] = all(healthy.get(s) == "healthy" for s in CORE)
    log(f"services: {healthy}")

    code, ready = http("GET", "/readyz")
    checks["/readyz returns 200"] = code == 200
    mode = ready.get("model_mode") if isinstance(ready, dict) else None
    result["model_mode"] = mode
    log(f"GET /readyz -> {code} {ready}")

    admin, reviewer = make_key("Verify admin", "admin"), make_key("Verify reviewer", "reviewer")
    log("created one admin key and one reviewer key inside the api container (not printed)")

    code, _ = http("POST", "/v1/requests", None, {})
    checks["request without a key is refused (401)"] = code == 401
    log(f"POST /v1/requests without a key -> {code}")

    body = {"topic": "Commercial shipping through the Strait of Hormuz",
            "questions": ["What happened to commercial shipping in the last 7 days, and how did officials respond?"],
            "from": "2026-10-12", "to": "2026-10-19", "geography": ["OMN", "ARE", "IND"],
            "sources": {"prefer": ["official"]}}
    code, sub = http("POST", "/v1/requests", admin, body)
    checks["request accepted (202)"] = code == 202
    rid = sub.get("report_id") if isinstance(sub, dict) else None
    log(f"POST /v1/requests -> {code} report {rid}")

    rep: dict = {}
    t = time.time()
    while rid and time.time() - t < 600:
        code, rep = http("GET", f"/v1/reports/{rid}", admin)
        if isinstance(rep, dict) and rep.get("status") in ("delivered", "in_review", "failed"):
            break
        time.sleep(1)
    stages = {s["stage"]: s["status"] for s in rep.get("stages", [])} if isinstance(rep, dict) else {}
    result["report"] = {"id": rid, "status": rep.get("status"), "seconds": round(time.time() - t, 1), "stages": stages,
                        "findings": len(rep.get("findings", [])), "versions": rep.get("versions")}
    checks["report delivered"] = rep.get("status") == "delivered"
    checks["all eight stages done"] = len(stages) == 8 and all(v == "done" for v in stages.values())
    log(f"report {rep.get('status')} after {result['report']['seconds']} s; stages {stages}")

    cited = [f for f in rep.get("findings", []) if f.get("sources") and f["sources"][0].get("passage")]
    checks["every finding carries a cited passage"] = bool(cited) and len(cited) == len(rep.get("findings", []))
    if cited:
        f = cited[0]
        result["example_finding"] = {"text": f["text"], "label": f["label"], "outlet": f["sources"][0]["outlet"],
                                     "published": f["sources"][0]["published"], "passage": f["sources"][0]["passage"]}
        log(f"finding {f['id']} [{f['label']}]: {f['text'][:110]}")
        log(f"  cited passage ({f['sources'][0]['outlet']}): {f['sources'][0]['passage'][:110]}")

    code, _ = http("GET", f"/r/{rid}")
    checks["brief is private before review (404)"] = code == 404
    log(f"GET /r/{rid} before publication -> {code}")
    code, pub = http("POST", f"/v1/reports/{rid}/publish", reviewer)
    checks["reviewer publishes the brief (200)"] = code == 200
    log(f"POST /v1/reports/{rid}/publish with the reviewer key -> {code} {pub}")
    code, page = http("GET", f"/r/{rid}")
    checks["published brief is public (200)"] = code == 200 and isinstance(page, str) and "<html" in page.lower()
    log(f"GET /r/{rid} after publication -> {code}, {len(page) if isinstance(page, str) else 0} bytes of HTML")

    result["passed"] = all(checks.values())
    result["seconds"] = round(time.time() - T0, 1)
    log(f"checks: {sum(checks.values())} of {len(checks)} passed; model_mode={mode}")
    for name, ok in checks.items():
        log(f"  {'PASS' if ok else 'FAIL'}  {name}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "verify_stack.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    (OUT / "verify_stack.log").write_text("\n".join(LOG) + "\n")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
