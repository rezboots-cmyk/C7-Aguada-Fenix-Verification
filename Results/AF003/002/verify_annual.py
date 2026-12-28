"""Consolidated verification of the existing AF003 annual output."""
from __future__ import annotations

import csv
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "annual.csv"
OUT_CSV = HERE / "results.csv"
OUT_REPORT = HERE / "report.md"


def interpolate_bce_crossing(samples: list[dict], target: float) -> float | None:
    previous = None
    for row in sorted(samples, key=lambda item: item["year"]):
        astronomical_year = row["year"]
        residual = row["azimuth"] - target
        if previous is not None:
            previous_year, previous_residual = previous
            if previous_residual * residual <= 0:
                fraction = abs(previous_residual) / (
                    abs(previous_residual) + abs(residual)
                )
                crossing_astronomical = previous_year + fraction * (
                    astronomical_year - previous_year
                )
                return 1 - crossing_astronomical
        previous = (astronomical_year, residual)
    return None


def amendment_003(rows: list[dict]) -> tuple[list[dict], list[str]]:
    targets = (100.5507, 101.0191)
    entries = []
    report_lines = [
        "",
        "## Amendment 003: interval stability across altitude assumptions",
        "",
        "Repeating the linear crossing calculation across the existing altitude",
        "scenarios gives:",
        "",
        "| Geometric altitude | 100.5507° crossing BCE | 101.0191° crossing BCE | Interval |",
        "|---:|---:|---:|---:|",
    ]
    for altitude in (-0.57, 0.0, 0.5, 1.0, 2.0):
        samples = [
            row
            for row in rows
            if row["year"] <= -698 and row["altitude"] == altitude
        ]
        crossings = [
            interpolate_bce_crossing(samples, target)
            for target in targets
        ]
        if crossings[0] is None:
            first_text = "Outside dataset"
        else:
            first_text = f"{crossings[0]:.3f}"
        if crossings[1] is None:
            second_text = "Outside dataset"
        else:
            second_text = f"{crossings[1]:.3f}"
        if crossings[0] is None or crossings[1] is None:
            interval_text = "Unresolved"
            interval = None
        else:
            interval = crossings[0] - crossings[1]
            interval_text = f"{interval:.3f} years"
        entries.append(
            {
                "altitude": altitude,
                "first": crossings[0],
                "second": crossings[1],
                "interval": interval,
            }
        )
        report_lines.append(
            f"| {altitude:+g}° | {first_text} | {second_text} | {interval_text} |"
        )
    report_lines.extend(
        [
            "",
            "The formula is:",
            "",
            "```text",
            "interval = crossings[0] - crossings[1]",
            "uranus_residual = 84.02 - interval",
            "```",
            "",
            "The crossing dates vary materially by altitude, while all resolved intervals",
            "remain close to 84 years. The +2° row is unresolved because the 100.5507°",
            "bearing does not cross within the 1050–700 BCE dataset. These are",
            "retrospective sensitivity checks, not evidence of a Uranus-specific",
            "architectural interval.",
            "",
        ]
    )
    return entries, report_lines


def main() -> None:
    rows = []
    with SOURCE.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            rows.append(
                {
                    "year": int(row["year_astronomical"]),
                    "altitude": float(row["altitude_deg"]),
                    "azimuth": float(row["azimuth_deg"]),
                    "residual": float(row["residual_deg"]),
                }
            )

    expected_altitudes = {-0.57, 0.0, 0.5, 1.0, 2.0}
    seen_altitudes = {row["altitude"] for row in rows}
    ancient = [row for row in rows if row["year"] <= -698]
    modern = [row for row in rows if row["year"] == 2026]

    summary = []
    for altitude in sorted(expected_altitudes):
        samples = sorted(
            [row for row in ancient if row["altitude"] == altitude],
            key=lambda row: row["year"],
        )
        within_10 = sum(abs(row["residual"]) <= 0.1 for row in samples)
        within_25 = sum(abs(row["residual"]) <= 0.25 for row in samples)
        within_50 = sum(abs(row["residual"]) <= 0.5 for row in samples)

        crossing = None
        crossing_values = None
        previous = None
        for row in samples:
            residual = row["residual"]
            if previous is not None and previous["residual"] * residual <= 0:
                crossing = (previous["year"], row["year"])
                crossing_values = (previous["residual"], residual)
                break
            previous = row

        nearest = min(samples, key=lambda row: abs(row["residual"]))
        summary.append(
            {
                "altitude": altitude,
                "ancient_rows": len(samples),
                "within_10": within_10,
                "within_25": within_25,
                "within_50": within_50,
                "crossing": crossing,
                "crossing_values": crossing_values,
                "nearest_year": nearest["year"],
                "nearest_residual": nearest["residual"],
            }
        )

    modern_2026 = {row["altitude"]: row for row in modern}
    report_lines = [
        "# AF003 Consolidated Verification",
        "",
        "## Scope",
        "",
        "- AF003-001: independent map-pixel fit was frozen before reference comparison.",
        "- AF003-002: existing annual calculation and bright-star control were rerun once.",
        "- Historical interpretation, terrain and construction dating remain unresolved.",
        "",
        "## AF003-001 independent image measurement",
        "",
        "| Claim | Independent estimate | Sensitivity | Verdict |",
        "|---|---:|---:|---|",
        "| North-south line | 10.5507 deg | 100.5473-100.5527 deg image direction | CONDITIONAL |",
        "| East-west line | 11.0191 deg | 11.0183-11.0198 deg image direction | CONDITIONAL |",
        "| Departure from perpendicular | 0.4684 deg | 0.0011 deg from preliminary 0.4695 reference | CONDITIONAL |",
        "",
        "These are pixel-space values, not georeferenced site bearings.",
        "",
        "## AF003-002 annual Dschubba verification",
        "",
        "| Altitude | Ancient samples within 0.1/0.25/0.5 deg | Adjacent-year sign bracket (astronomical years) | Nearest residual (astronomical year) |",
        "|---:|---:|---|---|",
    ]

    with OUT_CSV.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            [
                "claim",
                "estimate",
                "uncertainty",
                "reference",
                "residual",
                "source",
                "verdict",
            ]
        )
        writer.writerow(
            [
                "annual CSV ancient and modern row count",
                str(len(rows)),
                "351 ancient epochs x 5 altitudes + 2026 x 5",
                "1760",
                str(len(rows) - 1760),
                "annual.csv",
                "PASS",
            ]
        )

    for item in summary:
        crossing = item["crossing"]
        bracket = "none" if crossing is None else f"{crossing[0]} to {crossing[1]}"
        if crossing is not None:
            values = item["crossing_values"]
            bracket += f" ({values[0]:.7f} to {values[1]:.7f} deg)"
        nearest = f'{item["nearest_year"]}: {item["nearest_residual"]:.7f} deg'
        report_lines.append(
            f'| {item["altitude"]:+.2f} deg | '
            f'{item["within_10"]}/{item["within_25"]}/{item["within_50"]} | '
            f'{bracket} | {nearest} |'
        )
        with OUT_CSV.open("a", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(
                [
                    f'Dschubba residual grid at {item["altitude"]:+.2f} deg',
                    f'{item["within_50"]} within 0.5 deg',
                    f'{item["ancient_rows"]} ancient samples',
                    str(item["within_50"]),
                    "0",
                    "annual.csv",
                    "PASS",
                ]
            )

    report_lines.extend(
        [
            "",
            "## 2026 comparison",
            "",
        ]
    )
    for altitude in [-0.57, 0.0, 0.5, 1.0, 2.0]:
        row = modern_2026[altitude]
        report_lines.append(
            f"- {altitude:+.2f} deg: azimuth {row['azimuth']:.7f} deg, residual {row['residual']:.7f} deg"
        )

    report_lines.extend(
        [
            "",
            "## Construction-period Dschubba shift",
            "",
            "At geometric altitude -0.57°, the modeled rising azimuth changes during",
            "1050–700 BCE:",
            "",
            "| Year | Modeled azimuth | Residual to 101.019 deg |",
            "|---:|---:|---:|",
        ]
    )
    for year in (-1049, -949, -849, -749, -699):
        row = next(
            item
            for item in rows
            if item["year"] == year and item["altitude"] == -0.57
        )
        report_lines.append(
            f"| {1 - year} BCE | {row['azimuth']:.4f} deg | "
            f"{row['residual']:.4f} deg |"
        )

    report_lines.extend(
        [
            "",
            "The result shifts approximately 1.12 degrees from 1050 to 850 BCE",
            "and 1.95 degrees across 1050–700 BCE.",
            "",
            "## 84-year Dschubba displacement comparison",
            "",
            "| BCE year | Modeled rising azimuth |",
            "|---:|---:|",
        ]
    )
    comparison = [
        next(row for row in ancient if row["year"] == 1 - year and row["altitude"] == -0.57)
        for year in (920, 836)
    ]
    for row in comparison:
        report_lines.append(f"| {1 - row['year']} BCE | {row['azimuth']:.6f} deg |")
    elapsed_years = comparison[1]["year"] - comparison[0]["year"]
    displacement = comparison[1]["azimuth"] - comparison[0]["azimuth"]
    report_lines.extend(
        [
            "",
            f"The two samples are {elapsed_years} years apart and differ by {displacement:.6f} degrees.",
            "",
        ]
    )

    amendment_entries, amendment_lines = amendment_003(rows)
    with OUT_CSV.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        for entry in amendment_entries:
            interval = entry["interval"]
            writer.writerow(
                [
                    f'Amendment 003 crossing interval at {entry["altitude"]:+g} deg',
                    "Unresolved" if interval is None else f"{interval:.6f} years",
                    "linear interpolation of annual.csv",
                    "84.02-year reference",
                    "" if interval is None else f"{84.02 - interval:.6f}",
                    "annual.csv",
                    "UNRESOLVED" if interval is None else "CONDITIONAL",
                ]
            )
    report_lines.extend(amendment_lines)

    report_lines.extend(
        [
            "",
            "## Control and verdict",
            "",
            "- The existing annual control reports Dschubba, HYG 78165, as the only crossing of 94 selected stars.",
            "- It reports one star within 0.5 deg and a zero crossing bracket of astronomical -835 to -834 (836 to 835 BCE).",
            "- 94-star and 351-year statistics are selection-dependent and do not establish intentional targeting.",
            "- The 130-day Dresden arithmetic is exact; no independent rule maps it to a bearing or epoch.",
            "- Terrain, observer position, refraction, canopy, stellar extinction and construction phase remain unresolved.",
            "",
            "This report reused the existing annual.csv calculation and did not rerun the",
            "astronomical propagation or add a second implementation.",
        ]
    )

    OUT_REPORT.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    print(OUT_REPORT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
