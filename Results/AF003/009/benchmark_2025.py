"""Reproduce the 2025 C7 dawn test using Astronomy Engine and JPL DE440."""
from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

import astronomy as a
import naif_de440
import numpy as np
from skyfield.api import load, load_file, wgs84

HERE = Path(__file__).resolve().parent
KERNEL = Path(naif_de440.de440)
SOURCE = HERE / "reference-2025.csv"
OUTPUT = HERE / "benchmark-2025-independent.csv"
SITE = a.Observer(17.80532, -91.14111, 0)


def main() -> None:
    with SOURCE.open(encoding="utf-8-sig", newline="") as stream:
        supplied = list(csv.DictReader(stream))
    expected_dates = [dt.date(2025, 1, 1) + dt.timedelta(days=i) for i in range(365)]
    supplied_by_date = {
        dt.datetime.strptime(row["Aguada_Fenix_local_date"], "%m/%d/%Y").date(): row
        for row in supplied
    }
    if len(supplied) != 365 or set(supplied_by_date) != set(expected_dates):
        raise ValueError("The reference must contain exactly one row for each 2025 date")

    timescale = load.timescale(builtin=True)
    planets = load_file(str(KERNEL))
    observer = planets["earth"] + wgs84.latlon(17.80532, -91.14111, elevation_m=0)
    sun = planets["sun"]
    venus = planets["venus"]
    engine_dawns = []
    engine_altitudes = []
    for day in expected_dates:
        start = a.Time.Make(day.year, day.month, day.day, 6, 0, 0)
        dawn = a.SearchAltitude(a.Body.Sun, SITE, a.Direction.Rise, start, 0.5, -6.0)
        if dawn is None:
            raise ValueError(f"No engine dawn on {day}")
        position = a.Equator(a.Body.Venus, dawn, SITE, True, True)
        engine_dawns.append(dawn.ut + 2451545.0)
        engine_altitudes.append(a.Horizon(dawn, SITE, position.ra, position.dec, a.Refraction.Airless).altitude)

    def solar_altitude(jd: np.ndarray) -> np.ndarray:
        t = timescale.ut1_jd(jd)
        return observer.at(t).observe(sun).apparent().altaz()[0].degrees

    center = np.array(engine_dawns)
    lower = center - 15 / 1440
    upper = center + 15 / 1440
    if not np.all((solar_altitude(lower) < -6) & (solar_altitude(upper) >= -6)):
        raise ValueError("JPL sunrise is not bracketed by the 30-minute search window")
    for _ in range(28):
        middle = (lower + upper) / 2
        below = solar_altitude(middle) < -6
        lower = np.where(below, middle, lower)
        upper = np.where(below, upper, middle)
    jpl_jd = (lower + upper) / 2
    jpl_t = timescale.ut1_jd(jpl_jd)
    jpl_altitudes = observer.at(jpl_t).observe(venus).apparent().altaz()[0].degrees
    if not np.all(np.abs(solar_altitude(jpl_jd) + 6) < 1e-5):
        raise ValueError("JPL dawn solver did not converge to solar altitude -6 degrees")

    disagreements = 0
    reference_disagreements = 0
    with OUTPUT.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["local_date", "engine_dawn_jd_ut1", "de440_dawn_jd_ut1",
                         "engine_minus_de440_dawn_seconds", "engine_venus_deg",
                         "de440_venus_deg", "engine_minus_de440_venus_deg",
                         "engine_ge5", "de440_ge5", "supplied_de440s_venus_deg"])
        for date, e_jd, j_jd, e_alt, j_alt in zip(expected_dates, engine_dawns, jpl_jd,
                                                   engine_altitudes, jpl_altitudes):
            e_flag, j_flag = e_alt >= 5, j_alt >= 5
            ref = supplied_by_date[date]
            disagreements += e_flag != j_flag
            reference_disagreements += j_flag != bool(int(ref["DE440s_ge5"]))
            writer.writerow([date.isoformat(), f"{e_jd:.10f}", f"{j_jd:.10f}",
                             f"{(e_jd - j_jd) * 86400:.6f}", f"{e_alt:.9f}",
                             f"{j_alt:.9f}", f"{e_alt - j_alt:.9f}",
                             int(e_flag), int(j_flag), ref["DE440s_Venus_deg"]])
    dalt = np.abs(np.array(engine_altitudes) - jpl_altitudes)
    dtime = np.abs((np.array(engine_dawns) - jpl_jd) * 86400)
    dref = np.array([abs(jpl_altitudes[i] - float(supplied_by_date[day]["DE440s_Venus_deg"]))
                     for i, day in enumerate(expected_dates)])
    print(f"Dates: {len(expected_dates)}; engine/JPL classification disagreements: {disagreements}")
    print(f"JPL/reference classification disagreements: {reference_disagreements}")
    print(f"Engine/JPL altitude difference abs mean/max: {np.mean(dalt):.9f}/{np.max(dalt):.9f} degrees")
    print(f"Engine/JPL UT1 dawn difference abs mean/max: {np.mean(dtime):.6f}/{np.max(dtime):.6f} seconds")
    print(f"JPL/supplied JPL altitude difference abs mean/max: {np.mean(dref):.9f}/{np.max(dref):.9f} degrees")
    print(f"JPL >=5°: {sum(jpl_altitudes >= 5)}; output: {OUTPUT}")
    planets.close()


if __name__ == "__main__":
    main()
