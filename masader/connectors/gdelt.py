"""GDELT DOC 2.0 article list (IF-12): discovery only. GDELT returns links and titles; the finding cites
the linked article, tiered by its outlet. At most one request per 5 seconds; a retry after HTTP 429 waits
6, 12 and 24 s (the earlier 2 s retry was itself inside the 5 s limit and was refused again, D-33)."""
from __future__ import annotations

import datetime as dt
import re
import threading
import time

import httpx

from ..processing.ingest import RawItem
from .base import SourceFailed, get_with_retry

_lock = threading.Lock()
_last = [0.0]
MIN_INTERVAL_S = 5.0


def parse_artlist(code: str, data: dict) -> list[RawItem]:
    out = []
    for a in data.get("articles", []):
        try:
            published = dt.datetime.strptime(a["seendate"], "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.UTC)
        except (KeyError, ValueError):
            continue
        if not a.get("url") or not a.get("title"):
            continue
        lang = {"English": "en", "Arabic": "ar"}.get(a.get("language", ""), None)
        out.append(RawItem(code, a["url"], a["title"], a["title"], published, lang))
    return out


_DASHED = re.compile(r'(?<!["\w-])([A-Za-z0-9]+(?:-[A-Za-z0-9]+)+)(?!["\w-])')


def safe_query(query: str) -> str:
    """GDELT rejects a bare word with a dash ("al-Shabaab") as an illegal character and asks for quotes; quote it.
    Text already inside quotes is left alone."""
    parts = query.split('"')
    return '"'.join(p if i % 2 else _DASHED.sub(r'"\1"', p) for i, p in enumerate(parts))


class GDELTConnector:
    def __init__(self, source: dict, query: str, timespan: str = "7d", client: httpx.Client | None = None, sleep=None):
        self.code, self.url, self.query, self.timespan = source["code"], source["endpoint"], safe_query(query), timespan
        self.client = client or httpx.Client()
        self.sleep = sleep or time.sleep

    def fetch(self) -> list[RawItem]:
        with _lock:                                   # politeness: <= 1 request / 5 s per process
            wait = _last[0] + MIN_INTERVAL_S - time.monotonic()
            if wait > 0:
                self.sleep(wait)
            _last[0] = time.monotonic()
        try:
            r = get_with_retry(self.client, self.url, sleep=self.sleep, backoff_base=MIN_INTERVAL_S + 1,
                               params={"query": self.query, "mode": "artlist", "format": "json",
                                       "maxrecords": 250, "timespan": self.timespan})
        finally:
            _last[0] = time.monotonic()               # the next query waits 5 s from the last attempt, not the first
        try:
            data = r.json()
        except ValueError as e:                       # GDELT answers errors as plain text with HTTP 200
            raise SourceFailed(f"non-JSON answer: {r.text[:120]}") from e
        return parse_artlist(self.code, data)
