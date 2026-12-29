"""Reproduce exploratory counts using C7 activation days, not Dresden phases."""
from __future__ import annotations

import csv
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "aligned.csv"


def summarize(rows: list[dict[str, str]]) -> dict[str, int]:
    phases = [int(row["Days_since_activation"]) for row in rows]
    before = [int(row["Cycle_days"]) - phase for row, phase in zip(rows, phases)]
    previous_resets = {
        int(row["Activation_days_from_GMT584283"])
        for row, phase in zip(rows, phases) if phase == 42
    }
    next_resets = {
        int(row["Activation_days_from_GMT584283"]) + int(row["Cycle_days"])
        for row, delta in zip(rows, before) if delta == 42
    }
    a = [int(row["Evening_days_from_GMT584283"]) for row, phase in zip(rows, phases) if phase == 194]
    b = [int(row["Evening_days_from_GMT584283"]) for row, phase in zip(rows, phases) if phase == 278]
    return {
        "rows": len(rows),
        "day_zero": phases.count(0),
        "day_eight": phases.count(8),
        "42_after_activation": phases.count(42),
        "42_before_next_activation": before.count(42),
        "same_reset_with_both_42_day_offsets": len(previous_resets & next_resets),
        "physical_phase_194": len(a),
        "physical_phase_278": len(b),
        "all_194_278_pairs": len(a) * len(b),
        "194_278_pairs_80_to_88_years": sum(
            80 * 365.2425 <= abs(x - y) <= 88 * 365.2425 for x in a for y in b
        ),
    }


def main() -> None:
    with SOURCE.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    for label, count in summarize(rows).items():
        print(f"{label}: {count}")


if __name__ == "__main__":
    main()
