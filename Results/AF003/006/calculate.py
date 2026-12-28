"""Reproduce the targeted AF003 timing, stellar and modern lidar checks."""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import TypedDict
from unittest.mock import patch

import astronomy as a
import astronomy.astronomy as engine

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CATALOG = REPO / "AF003" / "stars.csv"
CATALOG_SHA256 = "d9f69fd86bbf90a4e4d52b4c5c53eacfa6dfc0bfdef85bfd94f095e0bebe4ebd"
OBSERVER = a.Observer(17.80532, -91.14111, 0)
DTM = "https://opentopography.s3.sdsc.edu/raster/MX19_Inomata/MX19_Inomata_be/MxUM_GEG50_3C.tif"
DSM = "https://opentopography.s3.sdsc.edu/raster/MX19_Inomata/MX19_Inomata_hh/MxUM_GEF50_3C.tif"
PROFILE = HERE / "lidar_profile.csv"


class Timing(TypedDict):
    scenario: str
    offset_seconds: float
    opposition_ut1: str
    opposition_tt_days: float
    uranus_apparent_alt_deg: float
    sun_geometric_alt_deg: float
    moon_apparent_alt_deg: float
    nearest_transit_ut1: str
    transit_apparent_alt_deg: float
    transit_sun_geometric_alt_deg: float
    transit_minus_opposition_hours: float


class StarResult(TypedDict):
    bce_year: int
    astronomical_year: int
    altitude_deg: float
    declination_deg: float
    rising_azimuth_deg: float


def horizontal(body: a.Body, time: a.Time, refraction: a.Refraction) -> a.HorizontalCoordinates:
    eq = a.Equator(body, time, OBSERVER, True, True)
    return a.Horizon(time, OBSERVER, eq.ra, eq.dec, refraction)


def dt_scenarios() -> list[Timing]:
    original = engine._DeltaT
    opposition = a.SearchRelativeLongitude(a.Body.Uranus, 0, a.Time.Make(-971, 1, 1, 0, 0, 0))
    sigma = 0.8 * ((-971 - 1820) / 100) ** 2
    scenarios = [("stress -6 h", -21600), ("stress -1 h", -3600), ("model -1 sigma", -sigma),
                 ("nominal", 0), ("model +1 sigma", sigma), ("stress +1 h", 3600),
                 ("stress +6 h", 21600)]
    rows: list[Timing] = []
    for label, offset in scenarios:
        with patch.object(engine, "_DeltaT", lambda ut, shift=offset: original(ut) + shift):
            time = a.Time.FromTerrestrialTime(opposition.tt)
            before = a.SearchHourAngle(a.Body.Uranus, OBSERVER, 0, time, -1).time
            after = a.SearchHourAngle(a.Body.Uranus, OBSERVER, 0, time, +1).time
            transit = min((before, after), key=lambda candidate: abs(candidate.tt - time.tt))
            u = horizontal(a.Body.Uranus, time, a.Refraction.Normal)
            sun = horizontal(a.Body.Sun, time, a.Refraction.Airless)
            moon = horizontal(a.Body.Moon, time, a.Refraction.Normal)
            transit_u = horizontal(a.Body.Uranus, transit, a.Refraction.Normal)
            transit_sun = horizontal(a.Body.Sun, transit, a.Refraction.Airless)
            rows.append({
                "scenario": label, "offset_seconds": float(offset), "opposition_ut1": str(time).removesuffix("Z"),
                "opposition_tt_days": time.tt, "uranus_apparent_alt_deg": u.altitude,
                "sun_geometric_alt_deg": sun.altitude, "moon_apparent_alt_deg": moon.altitude,
                "nearest_transit_ut1": str(transit).removesuffix("Z"),
                "transit_apparent_alt_deg": transit_u.altitude,
                "transit_sun_geometric_alt_deg": transit_sun.altitude,
                "transit_minus_opposition_hours": (transit.tt - time.tt) * 24,
            })
    return rows


def dschubba() -> list[StarResult]:
    if hashlib.sha256(CATALOG.read_bytes()).hexdigest() != CATALOG_SHA256:
        raise ValueError("HYG catalog SHA-256 does not match the AF003 input")
    with CATALOG.open(encoding="utf-8", newline="") as stream:
        star = next(row for row in csv.DictReader(stream) if row["proper"] == "Dschubba")
    rows: list[StarResult] = []
    latitude = math.radians(OBSERVER.latitude)
    for year in (1400, 1385, 1200, 1135):
        time = a.Time.Make(1 - year, 1, 1, 0, 0, 0)
        vector = a.Vector(
            *[float(star[axis]) + time.tt / 365.25 * float(star["v" + axis]) for axis in "xyz"],
            time,
        )
        declination = math.radians(a.EquatorFromVector(a.RotateVector(a.Rotation_EQJ_EQD(time), vector)).dec)
        for altitude in (-0.57, 0.0, 0.5, 1.0, 2.0):
            h = math.radians(altitude)
            cosine = (math.sin(declination) - math.sin(latitude) * math.sin(h)) / (math.cos(latitude) * math.cos(h))
            if not -1 <= cosine <= 1:
                raise ValueError(f"No rising azimuth for {year} BCE at {altitude} degrees")
            rows.append({"bce_year": year, "astronomical_year": 1-year, "altitude_deg": altitude,
                         "declination_deg": math.degrees(declination),
                         "rising_azimuth_deg": math.degrees(math.acos(cosine))})
    return rows


def fetch_lidar() -> None:
    import rasterio
    from rasterio.warp import transform

    xs, ys = transform("EPSG:4326", "EPSG:32615",
                       [OBSERVER.longitude, OBSERVER.longitude],
                       [OBSERVER.latitude, OBSERVER.latitude + 0.01])
    dx, dy = xs[1] - xs[0], ys[1] - ys[0]
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    points = [(xs[0] + ux * distance, ys[0] + uy * distance) for distance in range(1001)]
    options = dict(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_TIMEOUT="30",
                   GDAL_HTTP_MAX_RETRY="1", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif")
    with rasterio.Env(**options), rasterio.open(DTM) as terrain, rasterio.open(DSM) as surface:
        if terrain.crs.to_epsg() != 32615 or surface.crs.to_epsg() != 32615:
            raise ValueError("Unexpected lidar coordinate system")
        ground = list(terrain.sample(points, masked=True))
        top = list(surface.sample(points, masked=True))
        rows = []
        for distance, (g, s) in enumerate(zip(ground, top, strict=True)):
            rows.append([distance, f"{xs[0] + ux*distance:.6f}", f"{ys[0] + uy*distance:.6f}",
                         "" if g.mask[0] else f"{float(g[0]):.6f}",
                         "" if s.mask[0] else f"{float(s[0]):.6f}"])
    with PROFILE.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["distance_m", "utm_easting_m", "utm_northing_m", "dtm_ellipsoid_m", "dsm_ellipsoid_m"])
        writer.writerows(rows)


def profile_summary() -> dict[str, float | int]:
    with PROFILE.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 1001 or [int(row["distance_m"]) for row in rows] != list(range(1001)):
        raise ValueError("Expected complete 0–1000 m sampled profile")
    if any(not row["dtm_ellipsoid_m"] or not row["dsm_ellipsoid_m"] for row in rows):
        raise ValueError("The sampled profile has lidar no-data values")
    observer_ground = float(rows[0]["dtm_ellipsoid_m"])
    observer_eye = observer_ground + 1.7
    maximums = {}
    crossings = 0
    for column in ("dtm_ellipsoid_m", "dsm_ellipsoid_m"):
        angles = [
            (math.degrees(math.atan2(float(row[column]) - observer_eye, int(row["distance_m"]))),
             int(row["distance_m"]))
            for row in rows[1:]
        ]
        maximums[column] = max(angles)
        if column == "dsm_ellipsoid_m":
            crossings = sum(angle >= OBSERVER.latitude for angle, _ in angles)
    return {
        "origin_dtm_m": observer_ground,
        "origin_dsm_m": float(rows[0]["dsm_ellipsoid_m"]),
        "eye_m": observer_eye,
        "dtm_max_deg": maximums["dtm_ellipsoid_m"][0],
        "dtm_max_distance_m": maximums["dtm_ellipsoid_m"][1],
        "dsm_max_deg": maximums["dsm_ellipsoid_m"][0],
        "dsm_max_distance_m": maximums["dsm_ellipsoid_m"][1],
        "surface_pole_intersections": crossings,
    }


def write_rows(path: Path, rows: Sequence[Mapping[str, object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch-lidar", action="store_true", help="Refresh 2019 lidar samples from public rasters")
    args = parser.parse_args()
    if args.fetch_lidar:
        fetch_lidar()
    timing = dt_scenarios()
    stars = dschubba()
    profile = profile_summary()
    write_rows(HERE / "delta_t.csv", timing)
    write_rows(HERE / "dschubba.csv", stars)
    timing_lines = [
        f"| {row['scenario']} | {float(row['offset_seconds'])/3600:+.3f} | {float(row['uranus_apparent_alt_deg']):.2f}° | "
        f"{float(row['sun_geometric_alt_deg']):.2f}° | {float(row['moon_apparent_alt_deg']):.2f}° | "
        f"{float(row['transit_minus_opposition_hours']):+.2f} | {float(row['transit_sun_geometric_alt_deg']):.2f}° |"
        for row in timing
    ]
    star_lines = [
        f"| {row['bce_year']} BCE | {float(row['rising_azimuth_deg']):.3f}° |"
        for row in stars if row["altitude_deg"] == -0.57
    ]
    report = [
        "# AF003 targeted checks — ancient timing, Dschubba and northern lidar",
        "",
        "**Status: conditional computational and modern-data checks; no ancient observatory established.**",
        "",
        "## 1. Opposition time and ΔT sensitivity",
        "",
        "The [prior single-opposition reconstruction](../004/report.md) gives a modeled culmination altitude **86.06°**, not 89–90°. At k = 0.25 mag/airmass, the total modeled atmospheric extinction there is about **0.251 mag** (only about 0.001 mag more than at zenith). Its modeled brightness +5.3708 gives a 12.54° threshold with limiting magnitude 6.5; +5.38 gives 12.65°. These magnitudes are not independently validated ancient observations.",
        "",
        "The nominal engine ΔT = TT−UT1 is about **6.92 hours**; that is the modeled value, **not its uncertainty**. For illustration, the Morrison–Stephenson 2004 approximation cited by EclipseWise gives a modeled standard error of roughly **623 seconds (10.4 minutes)** at astronomical year −971. It is an old model-dependent estimate, not a proven error bar. The ±1 h and ±6 h cases below are uncalibrated stress tests, not confidence limits.",
        "",
        "The opposition's terrestrial time is held fixed and the ΔT model is shifted consistently for all bodies. The engine's pinned internal ΔT function is temporarily overridden and restored; no claim is made about the probability of any offset. Altitudes are at the precise heliocentric-relative-longitude event, not an entire night. The last columns refer to whichever culmination is nearest in TT.",
        "",
        "| Case | ΔT offset h | Uranus apparent alt | Sun geometric alt | Moon apparent alt | Nearest transit relative to opposition h | Sun alt at transit |",
        "|---|---:|---:|---:|---:|---:|---:|",
        *timing_lines,
        "",
        "In the nominal and ±1σ cases the modeled instant occurs in astronomical darkness. The −6 h stress case places that instant in daylight; the nearest culmination is a separate time. In all cases this is only an unobstructed geometry check: atmospheric conditions, canopy, lunar sky brightness and human detection remain unresolved.",
        "",
        "## 2. Early Dschubba and an earlier structure",
        "",
        "HYG J2000 space motion and Astronomy Engine precession/nutation are reused, not independently reimplemented. Values use January 1 and geometric stellar altitude −0.57°; changing the skyline/refraction changes the azimuth. The interval below corresponds to dated underlying material, not proven dated stellar observations.",
        "",
        "| Epoch | Modeled rising azimuth |",
        "|---|---:|",
        *star_lines,
        "",
        "Thus the suggested roughly 98° is a reasonable model result near 1400–1385 BCE under this altitude assumption. The other four altitude assumptions are in `dschubba.csv`. No orientation for a structure at the earlier layer is established here. An early-star alignment becomes testable only if an independently dated earlier construction and surveyed bearing are found, together with a specified prior prediction; the absence of such a bearing is not a falsification.",
        "",
        "## 3. Northern horizon: 2019 lidar, not ancient vegetation",
        "",
        "A 2019 [NCALM/OpenTopography lidar dataset](https://doi.org/10.5069/G95B00NF) provides a 0.5 m bare-earth terrain model (DTM) and a highest-hit surface model (DSM). A true-north ray was approximated in UTM zone 15N from **17.80532° N, 91.14111° W** for 0–1000 m at 1 m spacing. This is one approximate map coordinate, not a surveyed observation point. The observer eye is 1.7 m above the **modern DTM**, which already includes present-day platform topography; this is not a 1400 BCE ground or staged-platform reconstruction.",
        "",
        f"At the selected point the DTM is {float(profile['origin_dtm_m']):.2f} m and DSM {float(profile['origin_dsm_m']):.2f} m (ellipsoidal heights); the modeled eye is {float(profile['eye_m']):.2f} m. There were no no-data samples along the selected ray. The maximum sampled DTM angle is {float(profile['dtm_max_deg']):.2f}° at {profile['dtm_max_distance_m']} m; the maximum sampled DSM envelope angle is {float(profile['dsm_max_deg']):.2f}° at {profile['dsm_max_distance_m']} m. The {OBSERVER.latitude:.2f}° pole direction falls below the DSM envelope at {profile['surface_pole_intersections']} sampled distance(s).",
        "",
        "**This does not prove that the pole was blocked or clear.** The controlling surface sample is very close to the observer and highly sensitive to the position and 0.5 m pixels. A DSM is an upper envelope, not a 3-D description of opaque foliage; a canopy return above a ray does not show whether empty space lies beneath it. The ray is only 1 m sampled, one bearing and 1 km long; other distances/directions, occlusions, horizontal accuracy and tree classification require field survey or point-cloud analysis. Modern 2019 vegetation cannot establish the ancient canopy, river course or clearing.",
        "",
        "## Reproduce",
        "",
        "`python -m pip install -r Results/AF003/006/requirements.txt`; obtain and verify `AF003/stars.csv` as described in `AF003/README.md`. Run `python Results/AF003/006/calculate.py` to use the included numerical lidar snapshot and generate the report and two CSVs; add `--fetch-lidar` to refresh the profile from the public 2019 raster sources using HTTP range requests. Run `python -m unittest discover -s Results/AF003/006 -p \"test_*.py\"`. Re-fetching may vary if the remote dataset changes and needs network access.",
        "",
        "## Sources",
        "",
        f"- Inomata, T. (2022), *Lidar Survey of Middle Usumacinta Region, Mexico*, NCALM, distributed by OpenTopography, [doi:10.5069/G95B00NF](https://doi.org/10.5069/G95B00NF), CC BY 4.0; modified by sampling the [DTM]({DTM}) and [DSM]({DSM}) along a northward ray. Retrieved 2026-12-28. Heights refer to IGS-08 ellipsoidal coordinates.",
        "- [EclipseWise uncertainty discussion](https://mail.eclipsewise.com/help/uncertainty.html); [NASA ΔT overview](https://eclipse.gsfc.nasa.gov/help/deltaT.html); [Astronomy Engine](https://github.com/cosinekitty/astronomy).",
        "- [HYG v4.1](https://github.com/astronexus/HYG-Database), David Nash/Astronexus, CC BY-SA 4.0; [image axis measurements](../001/report.md), [prior stellar model](../002/report.md), [northern canopy model](../005/report.md).",
        "",
    ]
    (HERE / "report.md").write_text("\n".join(report), encoding="utf-8")
    print(f"Generated {HERE / 'report.md'}")


if __name__ == "__main__":
    main()
