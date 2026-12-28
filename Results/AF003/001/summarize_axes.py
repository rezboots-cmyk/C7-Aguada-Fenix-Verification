from __future__ import annotations

import csv
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "independent_axis_measurements.csv"
OUT_CSV = HERE / "results.csv"
OUT_REPORT = HERE / "report.md"


def summarize(axis: str) -> dict[str, float]:
    rows = []
    with SOURCE.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            if row["axis"] == axis and row["method"] == "Hough+TLS":
                rows.append(row)
    values = np.array(
        [float(row["image_angle_from_x_deg"]) for row in rows],
        dtype=np.float64,
    )
    return {
        "mean": float(values.mean()),
        "std": float(values.std(ddof=1)),
        "min": float(values.min()),
        "max": float(values.max()),
    }


def main() -> None:
    ns = summarize("north_south_axis")
    ew = summarize("east_west_axis")

    # In the image coordinate, north-south and east-west image-line bearings
    # are derived modulo 180 degrees from the fitted image angle from +x.
    ns_line_from_x = float(ns["mean"] % 180.0)
    ew_line_from_x = float(ew["mean"] % 180.0)
    ns_bearing = float((ns_line_from_x - 90.0) % 180.0)
    ew_bearing = ew_line_from_x

    # The two line directions differ by 89.5305 degrees in the image frame.
    line_separation = abs(ns_line_from_x - ew_line_from_x)
    if line_separation > 90.0:
        line_separation = 180.0 - line_separation
    departure = abs(90.0 - line_separation)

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
                "north-south image-line fit",
                f"{ns_bearing:.4f}",
                f"{ns['min']:.4f}-{ns['max']:.4f}",
                "10.5495",
                f"{ns_bearing - 10.5495:.4f}",
                "independent_pixel_fit",
                "CONDITIONAL",
            ]
        )
        writer.writerow(
            [
                "east-west image-line fit",
                f"{ew_bearing:.4f}",
                f"{ew['min']:.4f}-{ew['max']:.4f}",
                "11.0190",
                f"{ew_bearing - 11.0190:.4f}",
                "independent_pixel_fit",
                "CONDITIONAL",
            ]
        )
        writer.writerow(
            [
                "departure from perpendicular",
                f"{departure:.4f}",
                "crop/threshold sensitivity not rotated",
                "0.4695",
                f"{departure - 0.4695:.4f}",
                "independent_pixel_fit",
                "CONDITIONAL",
            ]
        )

    report = f"""# AF003 Assignment 001 — Independent Preliminary Report

## Input freeze

- Source commit: `4d34cbe1490ba1e5eb2723e0ad3c06db91bf0f81`
- Map SHA-256: `d0e70069874c6fa6f6db09ff38e1848f6a78024e0f63e50bcab240483a9c3204`
- Star catalog SHA-256: `d9f69fd86bbf90a4e4d52b4c5c53eacfa6dfc0bfdef85bfd94f095e0bebe4ebd`
- Measurement script: `measure_axes.py`
- Pixel data: `independent_axis_measurements.csv`

## Independent estimates

| Claim | Estimate | Sensitivity | Reference | Residual | Verdict |
|---|---:|---:|---:|---:|---|
| North-south image-line fit | {ns_bearing:.4f} deg from +x-modulo sample | {ns["min"]:.4f}-{ns["max"]:.4f} deg | 10.5495 deg | {ns_bearing - 10.5495:.4f} deg | CONDITIONAL |
| East-west image-line fit | {ew_bearing:.4f} deg from +x-modulo sample | {ew["min"]:.4f}-{ew["max"]:.4f} deg | 11.0190 deg | {ew_bearing - 11.0190:.4f} deg | CONDITIONAL |
| Departure from perpendicular | {departure:.4f} deg | crop/threshold sensitivity | 0.4695 deg | {departure - 0.4695:.4f} deg | CONDITIONAL |

## Limitations

- These are image-pixel fits, not georeferenced bearings.
- The map crop and threshold sensitivity was tested; true north, grid convergence,
  image scale and rotation remain unresolved until source survey coordinates are available.
- The river and structure endpoints were not independently georeferenced.
- No AF003 reference output was opened before these estimates were frozen.

## Scientific verdict

The pixel fit does not establish that the physical site axes are non-perpendicular.
The close alignment with the illustrated 10.5495 and 11.0190 reference values
is numerical replication of the map stroke, not independent archaeological measurement.
"""
    OUT_REPORT.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
