"""Observed gap on a DEMO shift, plus an optional commission what-if.

Observed gap = sum of order screens - fuel - wallet delta.
The commission rate is not part of that formula. It only answers a separate
question: how much of the gap a placeholder rate would cover.
It is not an observed fee and not an official aggregator tariff.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

# 500 = 5.00%. Illustrative what-if. Not an official aggregator rate.
DEFAULT_COMMISSION_RATE_BPS = 500


@dataclass(frozen=True)
class ShiftDay:
    day_id: str
    screens: tuple[int, ...]
    fuel: int
    wallet_delta: int

    def __post_init__(self) -> None:
        if not self.screens:
            raise ValueError("screens must not be empty")
        for amount in self.screens:
            if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
                raise ValueError("screen amounts must be integers >= 0")
        if isinstance(self.fuel, bool) or not isinstance(self.fuel, int) or self.fuel < 0:
            raise ValueError("fuel must be an integer >= 0")
        if isinstance(self.wallet_delta, bool) or not isinstance(self.wallet_delta, int):
            raise ValueError("wallet_delta must be an integer")


@dataclass(frozen=True)
class Reconciliation:
    screens_total: int
    fuel: int
    wallet_delta: int
    observed_gap: int
    what_if_commission: int
    gap_if_commission: int


def _as_int(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    return value


def commission_amount(amount: int, rate_bps: int = DEFAULT_COMMISSION_RATE_BPS) -> int:
    """Whole demo units. Truncates toward zero. No rounding up."""
    amount = _as_int(amount, "amount")
    rate_bps = _as_int(rate_bps, "rate_bps")
    if amount < 0:
        raise ValueError("amount must be >= 0")
    if not 0 <= rate_bps <= 10_000:
        raise ValueError("rate_bps must be between 0 and 10000")
    return (amount * rate_bps) // 10_000


def reconcile(
    day: ShiftDay,
    rate_bps: int = DEFAULT_COMMISSION_RATE_BPS,
) -> Reconciliation:
    """Observed facts first. The rate is applied only as a what-if."""
    total = sum(day.screens)
    observed_gap = total - day.fuel - day.wallet_delta
    what_if = commission_amount(total, rate_bps)
    return Reconciliation(
        screens_total=total,
        fuel=day.fuel,
        wallet_delta=day.wallet_delta,
        observed_gap=observed_gap,
        what_if_commission=what_if,
        gap_if_commission=observed_gap - what_if,
    )


def load_demo_fixture(path: Path) -> tuple[int, list[ShiftDay]]:
    """Load a fixture that is explicitly labeled DEMO."""
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("fixture must be a JSON object")
    if payload.get("label") != "DEMO":
        raise ValueError("fixture must be labeled DEMO")
    rate_bps = _as_int(payload.get("commission_rate_bps"), "commission_rate_bps")
    raw_days = payload.get("days")
    if not isinstance(raw_days, list) or not raw_days:
        raise ValueError("fixture must contain at least one day")
    days: list[ShiftDay] = []
    for item in raw_days:
        if not isinstance(item, dict):
            raise ValueError("each day must be an object")
        raw_screens = item.get("screens")
        if not isinstance(raw_screens, list):
            raise ValueError("each day needs a screens list")
        days.append(
            ShiftDay(
                day_id=str(item["id"]),
                screens=tuple(_as_int(amount, "screen") for amount in raw_screens),
                fuel=_as_int(item.get("fuel"), "fuel"),
                wallet_delta=_as_int(item.get("wallet_delta"), "wallet_delta"),
            )
        )
    return rate_bps, days


def _row(label: str, value: int) -> str:
    return f"  {label:<24}{value}"


def format_report(rate_bps: int, days: list[ShiftDay]) -> str:
    lines = [
        "DEMO fixtures only. Not a real shift and not an official aggregator tariff.",
        "Observed gap = screens total - fuel - wallet delta.",
        f"commission_rate_bps={rate_bps} is a what-if, not an observed fee.",
        "Amounts are demo units, not a recorded balance.",
        "",
    ]
    for day in days:
        result = reconcile(day, rate_bps)
        lines.append(day.day_id)
        lines.append(_row("screens total", result.screens_total))
        lines.append(_row("fuel", result.fuel))
        lines.append(_row("wallet delta", result.wallet_delta))
        lines.append(_row("observed gap", result.observed_gap))
        lines.append(_row("what-if commission", result.what_if_commission))
        lines.append(_row("gap if that commission", result.gap_if_commission))
        lines.append("")
    lines.append("The commission line does not explain the gap. It only shows a placeholder rate.")
    return "\n".join(lines)
