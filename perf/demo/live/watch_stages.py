"""Live view of one report for the worker-failure part of the demo: the eight stage rows as they are in the
database (status, attempts, lease), refreshed several times a second. Read-only."""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from masader.store.db import pool  # noqa: E402

ORDER = ["collect", "dedup", "extract", "verify", "label", "write", "validate", "render"]
C = {"done": "\033[38;5;78m", "running": "\033[38;5;215m", "pending": "\033[38;5;245m", "failed": "\033[38;5;203m"}
B, D, R = "\033[1m", "\033[38;5;245m", "\033[0m"


def frame(rid: str) -> tuple[str, str]:
    with pool().connection() as c:
        rep = c.execute("SELECT status::text AS status FROM reports WHERE id=%s", (rid,)).fetchone()
        rows = c.execute("SELECT stage::text AS stage, status::text AS status, attempts, lease_owner, "
                         "greatest(0, extract(epoch FROM lease_until - now())) AS left FROM report_stages WHERE report_id=%s",
                         (rid,)).fetchall()
    by = {r["stage"]: r for r in rows}
    out = [f"{B}report {rid}{R}   status: {B}{rep['status'] if rep else '?'}{R}", "",
           f"{D}  stage      status     attempts   lease held by         lease left{R}"]
    for s in ORDER:
        r = by.get(s) or {"status": "pending", "attempts": 0, "lease_owner": None, "left": None}
        owner = (r["lease_owner"] or "-")[:20]
        left = f"{r['left']:5.0f} s" if r["left"] is not None and r["status"] == "running" else "      -"
        att = f"{r['attempts']:<10}"
        att = f"{B}{C['running']}{att}{R}" if r["attempts"] > 1 else att
        out.append(f"  {s:<10} {C.get(r['status'], '')}{r['status']:<10}{R} {att} {owner:<20}  {left}")
    return "\n".join(out), (rep["status"] if rep else "")


def main() -> None:
    rid = sys.argv[1]
    sys.stdout.write("\033[2J\033[?25l")
    try:
        while True:
            text, status = frame(rid)
            sys.stdout.write("\033[H" + text + "\033[J\n")
            sys.stdout.flush()
            if status in ("delivered", "in_review", "failed"):
                time.sleep(0.5)
                text, status = frame(rid)
                sys.stdout.write("\033[H" + text + "\033[J\n")
                break
            time.sleep(0.25)
    finally:
        pool().close()
        sys.stdout.write("\033[?25h")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
