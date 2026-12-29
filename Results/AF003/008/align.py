"""Compare input Uranus evenings to a fixed extrapolation of the Venus table."""
from __future__ import annotations

import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "activation_dates.csv"
GMT = 584283
ANCHOR = 9 * 144000 + 9 * 7200 + 9 * 360 + 16 * 20
PERIOD = 584
STATIONS = (
    (0, "morning first appearance"),
    (236, "morning disappearance"),
    (326, "evening first appearance"),
    (576, "evening disappearance"),
)
DATE = re.compile(r"(\d+)-(\d\d)-(\d\d) BCE")


def gregorian_jdn(text: str) -> int:
    match = DATE.fullmatch(text)
    if match is None:
        raise ValueError(f"Unexpected date: {text!r}")
    bce, month, day = map(int, match.groups())
    if bce < 1 or not 1 <= month <= 12:
        raise ValueError(f"Invalid BCE date: {text!r}")
    year = 1 - bce
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    month_days = (31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    if not 1 <= day <= month_days[month - 1]:
        raise ValueError(f"Invalid Gregorian day: {text!r}")
    adjust = (14 - month) // 12
    shifted_year = year + 4800 - adjust
    shifted_month = month + 12 * adjust - 3
    return (day + (153 * shifted_month + 2) // 5 + 365 * shifted_year
            + shifted_year // 4 - shifted_year // 100 + shifted_year // 400 - 32045)


def nearest_station(day_count: int) -> tuple[int, str, int]:
    phase = (day_count - ANCHOR) % PERIOD
    candidates = []
    for station_phase, name in STATIONS:
        signed = (phase - station_phase + PERIOD // 2) % PERIOD - PERIOD // 2
        candidates.append((abs(signed), station_phase, name, signed))
    _, _, name, signed = min(candidates)
    return phase, name, signed


def main() -> None:
    with SOURCE.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None:
            raise ValueError("CSV has no header")
        input_fields = reader.fieldnames
        rows = list(reader)
    extra_fields = [
        "codex_584_phase_days", "nearest_codex_station", "days_from_nearest_codex_station",
        "codex_exact", "codex_within_1_day", "codex_within_7_days",
        "days_from_nearest_modeled_venus_activation", "modeled_venus_activation_same_day",
    ]
    output = HERE / "aligned.csv"
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=input_fields + extra_fields, lineterminator="\n")
        writer.writeheader()
        for line, row in enumerate(rows, 2):
            activation_jdn = gregorian_jdn(row["Venus_activation_Gregorian"])
            evening_jdn = gregorian_jdn(row["Uranus_evening_Gregorian"])
            next_jdn = gregorian_jdn(row["Next_activation_Gregorian"])
            activation = int(row["Activation_days_from_GMT584283"])
            evening = int(row["Evening_days_from_GMT584283"])
            elapsed = int(row["Days_since_activation"])
            cycle = int(row["Cycle_days"])
            if (activation_jdn != GMT + activation or evening_jdn != GMT + evening
                    or evening - activation != elapsed or next_jdn - activation_jdn != cycle
                    or not 0 <= elapsed <= cycle):
                raise ValueError(f"Inconsistent date or day count in source line {line}")
            phase, name, signed = nearest_station(evening)
            nearest_activation = min(elapsed, cycle - elapsed)
            row.update({
                "codex_584_phase_days": str(phase),
                "nearest_codex_station": name,
                "days_from_nearest_codex_station": str(signed),
                "codex_exact": "yes" if signed == 0 else "no",
                "codex_within_1_day": "yes" if abs(signed) <= 1 else "no",
                "codex_within_7_days": "yes" if abs(signed) <= 7 else "no",
                "days_from_nearest_modeled_venus_activation": str(nearest_activation),
                "modeled_venus_activation_same_day": "yes" if nearest_activation == 0 else "no",
            })
            writer.writerow(row)
    print(f"Wrote {len(rows)} rows to {output}")


if __name__ == "__main__":
    main()
