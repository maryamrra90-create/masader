"""Per-purpose AI budgets (NFR6, architecture E.4 and H.3).

Every model call attempt (first try, retry, fallback, JSON repair) reserves its worst-case cost before it
is sent, in the same transaction that writes its ai_calls row with outcome 'started'. The budgets table's
CHECK (reserved + spent <= cap) refuses an overspend even under concurrent reservations (measured in E1).
After the call, `settle` releases the reservation and books the charge.

Recorded spend and provider billing are different numbers. `call_cost` prices the token counts the provider
returns with each response at the list prices in config/routing.yaml, cache reads and writes included; the
result is stored in ai_calls.cost_usd and booked in full against the budget, even when it is above the
reservation (D-30; until 29 Nov 2026 the booked charge was capped at the reservation). What the
provider bills is on its invoice; eval/live_eval.py reports the recorded figure and says it was not
reconciled against the invoice.
"""
from __future__ import annotations

from .. import config
from ..settings import settings
from ..store.db import pool
from .errors import BudgetExhausted

CHARS_PER_TOKEN = 2.0     # conservative (Arabic text tokenises denser than English); over-reserving is safe


def estimate_tokens(text: str) -> int:
    """Upper-bound token estimate from characters. The architecture planned messages.count_tokens; a
    conservative estimate gives the same guarantee (reservation >= real cost) without an extra round trip."""
    return int(len(text) / CHARS_PER_TOKEN) + 16


def price(model: str) -> tuple[float, float]:
    base = model.removeprefix("sim:")              # simulated calls are priced as the model they stand in for
    pin, pout = config.routing()["prices_usd_per_mtok"][base]
    return float(pin), float(pout)


def cache_read_price(model: str) -> float:
    r = config.routing()
    base = model.removeprefix("sim:")
    if base in (r.get("cache_read_usd_per_mtok") or {}):
        return float(r["cache_read_usd_per_mtok"][base])
    return price(model)[0] * float(r.get("cache_read_factor", 0.1))


def call_cost(model: str, input_tokens: int, output_tokens: int, cache_read: int = 0, cache_write: int = 0) -> float:
    """List-price cost of one call from the provider's token counts. input_tokens includes the cached tokens;
    cache reads and writes are priced at their own rates (writes at cache_write_factor x the input price)."""
    pin, pout = price(model)
    plain = max(input_tokens - cache_read - cache_write, 0)
    wf = float(config.routing().get("cache_write_factor", 1.25))
    return round((plain * pin + cache_read * cache_read_price(model) + cache_write * pin * wf + output_tokens * pout) / 1e6, 5)


def worst_case(model: str, input_tokens: int, max_tokens: int) -> float:
    """Counted input with margin at the cache-write price, plus max_tokens (which bounds thinking and
    visible output together) at the output price."""
    r = config.routing()
    pin, pout = price(model)
    tin = input_tokens * r["input_margin"]
    return round((tin * pin * r["cache_write_factor"] + max_tokens * pout) / 1e6, 5)


def reserve(report_id: str | None, purpose: str, role: str, model: str, prompt_version: str, amount: float) -> int:
    with pool().connection() as c, c.transaction():
        ok = c.execute("UPDATE budgets SET reserved_usd = reserved_usd + %s WHERE purpose=%s AND period_start=%s "
                       "AND reserved_usd + spent_usd + %s <= cap_usd RETURNING 1",
                       (amount, purpose, settings.budget_period, amount)).fetchone()
        if not ok:
            raise BudgetExhausted(f"{role}: next {model} call may cost up to US${amount:.5f}, "
                                  f"more than is left of the {purpose} budget")
        row = c.execute("INSERT INTO ai_calls (report_id, purpose, role, model, prompt_version, reserved_usd, outcome) "
                        "VALUES (%s,%s,%s,%s,%s,%s,'started') RETURNING id",
                        (report_id, purpose, role, model, prompt_version, amount)).fetchone()
    return row["id"]


def settle(call_id: int, tin: int, tout: int, cost: float, ms: int | None, outcome: str, *,
           cache_read: int = 0, cache_write: int = 0) -> float:
    """Release the reservation and book the charge; returns the amount booked.

    Completed, invalid and refused outputs are booked at their recorded cost, even above the reservation
    (the reservation is an estimate made before the call); a fast HTTP error costs nothing; a timed-out,
    cancelled or lost call keeps its whole reservation as spent, because the provider may still bill it.
    The booking is limited only by what is left under the cap (the CHECK would refuse more); the part that
    did not fit is kept in ai_calls.overrun_usd so it is never silently lost."""
    with pool().connection() as c, c.transaction():
        row = c.execute("UPDATE ai_calls SET input_tokens=%s, output_tokens=%s, cache_read_tokens=%s, cache_write_tokens=%s, "
                        "cost_usd=%s, latency_ms=%s, outcome=%s WHERE id=%s AND outcome='started' RETURNING purpose, reserved_usd",
                        (tin, tout, cache_read, cache_write, cost, ms, outcome, call_id)).fetchone()
        if row is None:                                   # already settled by the stage or the reaper
            return 0.0
        reserved = row["reserved_usd"]
        if outcome in ("timeout", "cancelled", "lost"):
            charge = reserved
        elif outcome == "error":
            charge = 0
        else:
            charge = type(reserved)(str(cost))
        b = c.execute("SELECT cap_usd, reserved_usd, spent_usd FROM budgets WHERE purpose=%s AND period_start=%s FOR UPDATE",
                      (row["purpose"], settings.budget_period)).fetchone()
        room = b["cap_usd"] - (b["reserved_usd"] - reserved) - b["spent_usd"]
        booked = max(min(charge, room), 0)
        c.execute("UPDATE budgets SET reserved_usd = reserved_usd - %s, spent_usd = spent_usd + %s "
                  "WHERE purpose=%s AND period_start=%s", (reserved, booked, row["purpose"], settings.budget_period))
        c.execute("UPDATE ai_calls SET booked_usd=%s, overrun_usd=%s WHERE id=%s", (booked, charge - booked, call_id))
    return float(booked)


def remaining(purpose: str) -> float:
    with pool().connection() as c:
        row = c.execute("SELECT cap_usd - reserved_usd - spent_usd AS left FROM budgets WHERE purpose=%s AND period_start=%s",
                        (purpose, settings.budget_period)).fetchone()
    return float(row["left"]) if row else 0.0
