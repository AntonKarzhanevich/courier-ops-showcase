"""Observed gap from screens, fuel, and wallet. Commission is only a what-if."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from courier_ops.__main__ import main
from courier_ops.calc import (
    DEFAULT_COMMISSION_RATE_BPS,
    ShiftDay,
    commission_amount,
    format_report,
    load_demo_fixture,
    reconcile,
)

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "fixtures" / "demo" / "shifts.json"


def test_default_rate_is_a_round_placeholder() -> None:
    assert DEFAULT_COMMISSION_RATE_BPS == 500
    assert commission_amount(10_000) == 500


def test_commission_truncates_toward_zero() -> None:
    assert commission_amount(10_001, 500) == 500


def test_observed_gap_ignores_the_rate() -> None:
    day = ShiftDay("demo-day-1", screens=(4_000, 3_500, 2_500), fuel=2_000, wallet_delta=7_000)
    result = reconcile(day)
    assert result.screens_total == 10_000
    assert result.observed_gap == 1_000
    assert result.what_if_commission == 500
    assert result.gap_if_commission == 500


def test_day_two_uses_the_same_split() -> None:
    result = reconcile(
        ShiftDay("demo-day-2", screens=(5_000, 3_000), fuel=1_500, wallet_delta=6_000),
        rate_bps=500,
    )
    assert result.screens_total == 8_000
    assert result.observed_gap == 500
    assert result.what_if_commission == 400
    assert result.gap_if_commission == 100


def test_zero_rate_leaves_the_observed_gap_unchanged() -> None:
    result = reconcile(
        ShiftDay("x", screens=(1_000,), fuel=400, wallet_delta=600),
        rate_bps=0,
    )
    assert result.observed_gap == 0
    assert result.what_if_commission == 0
    assert result.gap_if_commission == 0


def test_fuel_can_exceed_the_screens() -> None:
    result = reconcile(
        ShiftDay("x", screens=(1_000,), fuel=2_000, wallet_delta=0),
        rate_bps=0,
    )
    assert result.observed_gap == -1_000


def test_rejects_bad_inputs() -> None:
    with pytest.raises(ValueError):
        commission_amount(-1)
    with pytest.raises(ValueError):
        commission_amount(100, 10_001)
    with pytest.raises(ValueError):
        commission_amount(True)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        ShiftDay("x", screens=(100,), fuel=-1, wallet_delta=0)
    with pytest.raises(ValueError):
        ShiftDay("x", screens=(), fuel=0, wallet_delta=0)
    with pytest.raises(ValueError):
        ShiftDay("x", screens=(-5,), fuel=0, wallet_delta=0)


def test_fixture_is_labeled_demo_and_matches_the_formula() -> None:
    raw = json.loads(FIXTURE.read_text(encoding="utf-8"))
    assert raw["label"] == "DEMO"
    assert "what-if" in raw["disclaimer"]
    assert "aggregator" in raw["disclaimer"]
    assert "gross" not in raw["days"][0]
    rate_bps, days = load_demo_fixture(FIXTURE)
    assert rate_bps == 500
    assert [day.day_id for day in days] == ["demo-day-1", "demo-day-2"]
    assert days[0].screens == (4_000, 3_500, 2_500)
    report = format_report(rate_bps, days)
    assert "not an official aggregator tariff" in report
    assert "what-if, not an observed fee" in report
    assert f"  {'observed gap':<24}{1000}" in report
    assert f"  {'gap if that commission':<24}{500}" in report
    assert f"  {'observed gap':<24}{500}" in report
    assert f"  {'gap if that commission':<24}{100}" in report


def test_prebaked_gross_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "shifts.json"
    path.write_text(
        json.dumps(
            {
                "label": "DEMO",
                "commission_rate_bps": 500,
                "days": [{"id": "x", "gross": 10000, "fuel": 0, "wallet_delta": 0}],
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="screens"):
        load_demo_fixture(path)


def test_fixture_without_demo_label_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "shifts.json"
    path.write_text(
        json.dumps(
            {
                "label": "REAL",
                "commission_rate_bps": 500,
                "days": [{"id": "x", "screens": [1], "fuel": 0, "wallet_delta": 0}],
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="DEMO"):
        load_demo_fixture(path)


def test_cli_prints_both_demo_days(capsys: pytest.CaptureFixture[str]) -> None:
    main()
    out = capsys.readouterr().out
    assert "DEMO fixtures only" in out
    assert "demo-day-2" in out
    assert "what-if, not an observed fee" in out
