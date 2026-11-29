"""Connector interface and the HTTP helper every live connector uses (architecture IF-12, IF-13):
20 s timeout, 3 retries with 2, 4 and 8 s backoff on timeouts, 429 and 5xx; then the source is skipped
and the failure noted, never retried in a loop. A source with a published rate limit passes a larger
`backoff_base` (GDELT: 6, 12, 24 s), and a Retry-After header is honoured up to 60 s (D-33)."""
from __future__ import annotations

import logging
import time
from collections.abc import Callable
from typing import Protocol

import httpx

from ..processing.ingest import RawItem

log = logging.getLogger("masader.connectors")
USER_AGENT = "Masader/1.0 (research brief generator; course project)"


class SourceFailed(Exception):
    """The source could not be read after the retries; the caller notes it and moves on."""


def retry_after(value: str | None, cap: float = 60.0) -> float:
    """Seconds asked for by a Retry-After header given as a number of seconds; 0 when absent or not a number."""
    try:
        return min(max(float(value), 0.0), cap) if value else 0.0
    except ValueError:
        return 0.0


class Connector(Protocol):
    code: str

    def fetch(self) -> list[RawItem]: ...


def get_with_retry(client: httpx.Client, url: str, *, params: dict | None = None, headers: dict | None = None,
                   retries: int = 3, sleep: Callable[[float], None] = time.sleep,
                   backoff_base: float = 2.0) -> httpx.Response:
    last: Exception | None = None
    for attempt in range(retries + 1):
        wait = backoff_base * 2 ** attempt
        try:
            r = client.get(url, params=params, headers={"User-Agent": USER_AGENT, **(headers or {})}, timeout=20.0)
            if r.status_code == 304:                     # not modified (conditional GET)
                return r
            if r.status_code == 429 or r.status_code >= 500:
                last = SourceFailed(f"HTTP {r.status_code}")
                wait = max(wait, retry_after(r.headers.get("Retry-After")))
            else:
                r.raise_for_status()
                return r
        except httpx.HTTPStatusError as e:
            raise SourceFailed(f"HTTP {e.response.status_code}") from e
        except httpx.HTTPError as e:
            last = e
        if attempt < retries:
            sleep(wait)
    raise SourceFailed(f"{url}: {last}")
