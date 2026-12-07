"""Print the DEMO shift report. Run from the repo: python -m courier_ops."""

from __future__ import annotations

import sys
from pathlib import Path

from courier_ops.calc import format_report, load_demo_fixture

FIXTURE = Path(__file__).resolve().parents[2] / "fixtures" / "demo" / "shifts.json"


def main() -> None:
    if not FIXTURE.is_file():
        print(f"Missing DEMO fixture: {FIXTURE}", file=sys.stderr)
        raise SystemExit(1)
    rate_bps, days = load_demo_fixture(FIXTURE)
    print(format_report(rate_bps, days))


if __name__ == "__main__":
    main()
