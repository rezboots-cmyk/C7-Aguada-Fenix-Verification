"""Extend the existing AF003 models using a small set of selected epochs."""
from __future__ import annotations

import csv
import importlib.util
import math
from pathlib import Path
from types import ModuleType

import astronomy as a

HERE = Path(__file__).resolve().parent
YEARS = (4000, 3500, 3000, 2500, 2000, 1500, 1400, 1000, 700)
PLANET_YEARS = (4000, 3000, 2000, 1400, 1000, 700)
NAMES = ("Polaris", "Kochab", "Thuban", "Pherkad")


def load_model(path: Path, name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load model from {path}")
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    return model


def dschubba_azimuth(star: dict[str, str], year: int, latitude: float) -> float:
    time = a.Time.Make(1 - year, 1, 1, 0, 0, 0)
    vector = a.Vector(
        *[float(star[axis]) + time.tt / 365.25 * float(star["v" + axis]) for axis in "xyz"],
        time,
    )
    dec = math.radians(a.EquatorFromVector(a.RotateVector(a.Rotation_EQJ_EQD(time), vector)).dec)
    phi = math.radians(latitude)
    altitude = math.radians(-0.57)
    cosine = (math.sin(dec) - math.sin(phi) * math.sin(altitude)) / (math.cos(phi) * math.cos(altitude))
    if not -1 <= cosine <= 1:
        raise ValueError(f"No rising azimuth for {year} BCE")
    return math.degrees(math.acos(cosine))


def main() -> None:
    northern = load_model(HERE.parent / "005" / "calculate.py", "af003_northern")
    planetary = load_model(HERE.parent / "004" / "calculate.py", "af003_planetary")
    stars = northern.load_stars()
    with northern.CATALOG.open(encoding="utf-8", newline="") as stream:
        dschubba = next(row for row in csv.DictReader(stream) if row["proper"] == "Dschubba")
    with (HERE / "stars.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["bce_year", "astronomical_year", "star", "pole_distance_deg",
                         "lower_altitude_deg", "upper_altitude_deg", "circumpolar_geometric",
                         "dschubba_rising_azimuth_deg_at_minus_0_57"])
        for year in YEARS:
            azimuth = dschubba_azimuth(dschubba, year, northern.SITE_LATITUDE)
            for star in stars:
                if star["proper"] in NAMES:
                    row = northern.star_result(star, year)
                    writer.writerow([year, 1 - year, row["star"], f'{row["pole_distance_deg"]:.6f}',
                                     f'{row["lower_altitude_deg"]:.6f}', f'{row["upper_altitude_deg"]:.6f}',
                                     "yes" if row["circumpolar"] else "no", f"{azimuth:.6f}"])
    with (HERE / "uranus.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["search_start_bce", "opposition_model_ut1_proleptic_gregorian", "jd_tt",
                         "heliocentric_au", "geocentric_au", "outside_atmosphere_v_mag"])
        for year in PLANET_YEARS:
            time = a.SearchRelativeLongitude(a.Body.Uranus, 0, a.Time.Make(1 - year, 1, 1, 0, 0, 0))
            if time is None:
                raise ValueError(f"No Uranus opposition found after start of {year} BCE")
            state = a.Illumination(a.Body.Uranus, time)
            magnitude, _ = planetary.photometry(state.hc, state.gc, a.RotationAxis(a.Body.Uranus, time).north)
            writer.writerow([year, str(time).removesuffix("Z"), f"{time.tt + 2451545:.9f}",
                             f"{state.hc.Length():.6f}", f"{state.gc.Length():.6f}", f"{magnitude:.6f}"])


if __name__ == "__main__":
    main()
