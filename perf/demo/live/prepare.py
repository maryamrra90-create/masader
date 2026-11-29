"""Preparation steps of the recorded live demo.

  prepare.py config DIR      copy config/ to DIR with the live sources switched on (for this run only)
  prepare.py init            migrate, seed sources and budgets (and the synthetic corpus when MODEL_MODE=simulated),
                             create a requester key and a reviewer key in DEMO_DIR/keys.json
  prepare.py ingest          fetch the real feeds and the GDELT queries of the demo topics, and store them
  prepare.py spend           recorded spend of every model call in the database

Nothing here prints or stores the Anthropic key."""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
DEMO = Path(os.environ.get("DEMO_DIR", ROOT / "perf" / "demo" / "work"))
TOPICS = json.loads((Path(__file__).parent / "topics.json").read_text())


def config(dest: str) -> None:
    import yaml
    d = Path(dest)
    shutil.copytree(ROOT / "config", d, dirs_exist_ok=True)
    reg = yaml.safe_load((d / "sources.yaml").read_text())
    for s in reg["sources"]:
        if "endpoint" in s:
            s["active"] = True
    (d / "sources.yaml").write_text(yaml.safe_dump(reg, sort_keys=False, allow_unicode=True))
    cap = float(os.environ.get("DEMO_MAX_USD", "1.2"))            # hard ceiling for the whole recording run
    bud = yaml.safe_load((d / "budgets.yaml").read_text())
    bud["caps_usd"] = {k: (cap if k == "live" else 0.01) for k in bud["caps_usd"]}
    (d / "budgets.yaml").write_text(yaml.safe_dump(bud, sort_keys=False))
    print(f"live sources switched on in {d}; budget for this run capped at US${cap}")


def init() -> None:
    from masader import cli
    from masader.settings import settings
    from masader.store.db import migrate
    migrate()
    print("seed:", cli.seed(fixtures=settings.model_mode == "simulated"))
    DEMO.mkdir(parents=True, exist_ok=True)
    keys = {role: cli.create_key(f"Demo {role}", f"demo-{role}@example.org", role, rate=1000)[1] for role in ("requester", "reviewer")}
    p = DEMO / "keys.json"
    p.write_text(json.dumps(keys))
    p.chmod(0o600)
    print("created a requester key and a reviewer key (local demo database only)")


def ingest() -> None:
    from masader import config as cfg
    from masader.connectors.base import SourceFailed
    from masader.connectors.gdelt import GDELTConnector
    from masader.connectors.rss import RSSConnector
    from masader.processing.ingest import ingest as store
    from masader.processing.ingest import sync_sources

    sync_sources()
    live = [s for s in cfg.sources() if "endpoint" in s]
    total = 0
    log = []

    def run(label: str, fn) -> bool:
        nonlocal total
        t0 = time.monotonic()
        try:
            items = fn()
            new = len(store(items))
            total += new
            print(f"  ok     {label:<58} {len(items):>4} items, {new:>4} new   {time.monotonic() - t0:5.1f} s", flush=True)
            log.append({"source": label, "ok": True, "fetched": len(items), "new": new})
            return True
        except (SourceFailed, OSError, ValueError) as e:
            print(f"  failed {label:<58} {type(e).__name__}: {str(e)[:60]}", flush=True)
            log.append({"source": label, "ok": False, "error": f"{type(e).__name__}: {e}"[:200]})
            return False

    print("Fetching live sources (headline, summary and link only):", flush=True)
    for s in live:
        if s["kind"] == "rss":
            run(s["outlet_name"], RSSConnector(s).fetch)
    gdelt = next((s for s in live if s["kind"] == "gdelt"), None)
    again = []
    for t in TOPICS["live"] if gdelt else []:
        q = f"{t['gdelt_query']} sourcelang:english"
        if not run(f"GDELT: {t['topic']}", GDELTConnector(gdelt, q, timespan="7d").fetch):
            again.append(t)
    if again:
        print("  GDELT refused some queries; waiting 30 s and asking once more", flush=True)
        time.sleep(30)
        for t in again:
            run(f"GDELT again: {t['topic']}", GDELTConnector(gdelt, f"{t['gdelt_query']} sourcelang:english", timespan="7d").fetch)
    DEMO.mkdir(parents=True, exist_ok=True)
    (DEMO / "ingest.json").write_text(json.dumps(log, indent=1))
    print(f"Stored {total} new items.", flush=True)


def spend() -> None:
    from masader.store.db import pool
    with pool().connection() as c:
        rows = c.execute("SELECT role, model, outcome, count(*) AS calls, coalesce(sum(cost_usd),0) AS usd FROM ai_calls "
                         "GROUP BY 1,2,3 ORDER BY 1,2,3").fetchall()
    out = [{**r, "usd": float(r["usd"])} for r in rows]
    total = round(sum(r["usd"] for r in out), 4)
    DEMO.mkdir(parents=True, exist_ok=True)
    note = "recorded spend: token counts times list prices, not the invoice"
    (DEMO / "spend.json").write_text(json.dumps({"total_usd": total, "by_role": out, "note": note}, indent=1, default=str))
    print(f"recorded spend of this run: US${total}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "config":
        config(sys.argv[2])
    elif cmd in ("init", "ingest", "spend"):
        try:
            {"init": init, "ingest": ingest, "spend": spend}[cmd]()
        finally:
            from masader.store.db import pool
            pool().close()
    else:
        raise SystemExit(__doc__)
