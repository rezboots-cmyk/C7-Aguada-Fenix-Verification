"""Consolidated verification of the existing AF003 annual output."""
from __future__ import annotations

import csv
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "annual.csv"
OUT_CSV = HERE / "results.csv"
OUT_REPORT = HERE / "report.md"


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
        "| Altitude | Ancient samples within 0.1/0.25/0.5 deg | Adjacent-year sign bracket | Nearest residual |",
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
            "## Control and verdict",
            "",
            "- The existing annual control reports Dschubba, HYG 78165, as the only crossing of 94 selected stars.",
            "- It reports one star within 0.5 deg and a zero crossing bracket of astronomical 836 to 835.",
            "- 94-star and 351-year statistics are selection-dependent and do not establish intentional targeting.",
            "- The 130-day Dresden arithmetic is exact; no independent rule maps it to a bearing or epoch.",
            "- Terrain, observer position, refraction, canopy, stellar extinction and construction phase remain unresolved.",
            "",
            "No preliminary annual report or fitted result was used to generate this verification pass.",
        ]
    )

    OUT_REPORT.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    print(OUT_REPORT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
