from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "annual.csv"
OUT = HERE / "residuals.png"


def main() -> None:
    data = {}
    with SOURCE.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            year = int(row["year_astronomical"])
            altitude = float(row["altitude_deg"])
            if year > 0:
                continue
            data.setdefault(altitude, []).append(
                (year, float(row["residual_deg"]))
            )

    fig, ax = plt.subplots(figsize=(10, 6))
    for altitude in sorted(data):
        points = sorted(data[altitude])
        years = [(-year - 1) for year, _ in points]
        residuals = [residual for _, residual in points]
        ax.plot(years, residuals, lw=1, label=f"{altitude:+.2f} deg")
    ax.axhline(0, color="black", lw=0.8)
    ax.axhspan(-0.5, 0.5, color="tab:green", alpha=0.12)
    ax.set_xlabel("BCE")
    ax.set_ylabel("Dschubba modeled azimuth residual (degrees)")
    ax.set_title("AF003 annual Dschubba residuals")
    ax.legend()
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(OUT, dpi=180)
    plt.close(fig)
    print(OUT)


if __name__ == "__main__":
    main()
