#!/usr/bin/env bash
# Starts or stops the real Masader processes for the recorded demo: API, two Celery worker pools and beat.
# Usage: stack.sh api|llm|cpu|beat|all|stop     (configuration comes from the environment, as in compose.yaml)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
D="${DEMO_DIR:-$ROOT/perf/demo/work}"; mkdir -p "$D/logs"
PY="${PY:-python}"; export PYTHONPATH="$ROOT"
cd "$ROOT"
one() {
  case "$1" in
    api)  nohup "$PY" -m uvicorn masader.api.app:app --port 8000 >>"$D/logs/api.log" 2>&1 & ;;
    llm)  nohup "$PY" -m celery -A masader.pipeline.celery_app worker -Q llm -P prefork -c 4 -n "llm@%h" --loglevel INFO >>"$D/logs/worker-llm.log" 2>&1 & ;;
    cpu)  nohup "$PY" -m celery -A masader.pipeline.celery_app worker -Q cpu,ingest -P prefork -c 3 -n "cpu@%h" --loglevel INFO >>"$D/logs/worker-cpu.log" 2>&1 & ;;
    beat) nohup "$PY" -m celery -A masader.pipeline.celery_app beat -s "$D/beat-schedule" --loglevel INFO >>"$D/logs/beat.log" 2>&1 & ;;
    *) echo "unknown part: $1" >&2; exit 2 ;;
  esac
  echo "started $1 (pid $!)"
}
case "${1:-all}" in
  all)  for p in api cpu llm beat; do one "$p"; done ;;
  stop) pkill -f "uvicorn masader.api.app" || true; pkill -f "masader.pipeline.celery_app" || true ;;
  *)    one "$1" ;;
esac
