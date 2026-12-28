"""Reproduce the single AF003-004 opposition and generate its outputs."""
from __future__ import annotations

import csv
import hashlib
import math
from pathlib import Path
from typing import TypedDict

import astronomy as a

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CATALOG = REPO / "AF003" / "stars.csv"
CATALOG_SHA256 = "d9f69fd86bbf90a4e4d52b4c5c53eacfa6dfc0bfdef85bfd94f095e0bebe4ebd"
OBSERVER = a.Observer(17.80532, -91.14111, 0)
BODY = a.Body.Uranus
EAST_AXIS = 101.0191
WEST_AXIS = 281.0191
K = 0.25
LIMIT = 6.5


class StarRecord(TypedDict):
    hyg_id: str
    name: str
    catalog_v_mag: float
    separation_deg: float
    altitude_geometric_deg: float
    azimuth_deg: float


def photometry(heliocentric: a.Vector, geocentric: a.Vector, pole: a.Vector) -> tuple[float, float]:
    def planetographic_latitude(vector: a.Vector) -> float:
        dot = pole.x * vector.x + pole.y * vector.y + pole.z * vector.z
        latitude = math.asin(-dot / vector.Length())
        return math.degrees(math.atan2(math.sin(latitude), 0.97707**2 * math.cos(latitude)))

    subsolar = planetographic_latitude(heliocentric)
    subearth = planetographic_latitude(geocentric)
    mean_abs_latitude = (abs(subsolar) + abs(subearth)) / 2
    magnitude = 5 * math.log10(heliocentric.Length() * geocentric.Length())
    return magnitude - 7.110 - 0.00084 * mean_abs_latitude, mean_abs_latitude


def airmass(apparent_altitude: float) -> float:
    if not 0 < apparent_altitude <= 90:
        raise ValueError("Kasten-Young calculation requires apparent altitude in (0, 90] degrees")
    return 1 / (
        math.sin(math.radians(apparent_altitude))
        + 0.50572 * (apparent_altitude + 6.07995) ** -1.6364
    )


def threshold_altitude(magnitude: float) -> float:
    low, high = 0.0, 90.0
    if magnitude + K * airmass(high) > LIMIT:
        raise ValueError("Object is fainter than the limiting magnitude even at zenith")
    for _ in range(60):
        middle = (low + high) / 2
        if magnitude + K * airmass(middle) > LIMIT:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def horizontal(body: a.Body, time: a.Time, refraction: a.Refraction) -> a.HorizontalCoordinates:
    equatorial = a.Equator(body, time, OBSERVER, True, True)
    return a.Horizon(time, OBSERVER, equatorial.ra, equatorial.dec, refraction)


def crossing(start: a.Time, end: a.Time, altitude: float) -> a.Time:
    left = horizontal(BODY, start, a.Refraction.Normal).altitude - altitude
    right = horizontal(BODY, end, a.Refraction.Normal).altitude - altitude
    if left * right > 0:
        raise ValueError("Altitude is not bracketed by the selected event times")
    for _ in range(45):
        mid = a.Time((start.ut + end.ut) / 2)
        value = horizontal(BODY, mid, a.Refraction.Normal).altitude - altitude
        if left * value <= 0:
            end = mid
        else:
            start, left = mid, value
    return a.Time((start.ut + end.ut) / 2)


def require_time(value: a.Time | None, label: str) -> a.Time:
    if value is None:
        raise ValueError(f"No {label} found in the search interval")
    return value


def formatted_time(time: a.Time) -> str:
    return str(time).removesuffix("Z") + " UT1"


def angle_difference(angle: float, reference: float) -> float:
    return (angle - reference + 180) % 360 - 180


def stars_at_opposition(time: a.Time) -> tuple[list[StarRecord], StarRecord]:
    if hashlib.sha256(CATALOG.read_bytes()).hexdigest() != CATALOG_SHA256:
        raise ValueError("HYG catalog SHA-256 does not match the AF003 input")
    uranus = a.GeoVector(BODY, time, True)
    rotation = a.Rotation_EQJ_EQD(time)
    stars: list[StarRecord] = []
    dschubba = None
    with CATALOG.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if not row["mag"] or float(row["mag"]) > 3.5 or row["id"] == "0":
                continue
            vector = a.Vector(
                *[float(row[axis]) + time.tt / 365.25 * float(row["v" + axis]) for axis in "xyz"],
                time,
            )
            eq = a.EquatorFromVector(a.RotateVector(rotation, vector))
            position = a.Horizon(time, OBSERVER, eq.ra, eq.dec, a.Refraction.Airless)
            item: StarRecord = {
                "hyg_id": row["id"],
                "name": row["proper"] or row["bf"] or f"HYG {row['id']}",
                "catalog_v_mag": float(row["mag"]),
                "separation_deg": a.AngleBetween(vector, uranus),
                "altitude_geometric_deg": position.altitude,
                "azimuth_deg": position.azimuth,
            }
            stars.append(item)
            if row["id"] == "78165":
                dschubba = item
    if dschubba is None:
        raise ValueError("Dschubba HYG 78165 not found in the selected catalog")
    return sorted(stars, key=lambda row: row["separation_deg"])[:10], dschubba


def svg_plot(samples: list[dict[str, str]], threshold: float) -> str:
    width, height = 900, 410
    left, top, plot_width, plot_height = 65, 35, 810, 300
    duration = float(samples[-1]["hours_after_sunset"])
    x = lambda hours: left + plot_width * hours / duration
    y = lambda altitude: top + plot_height * (90 - altitude) / 120
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="65" y="23" font-family="sans-serif" font-size="16">AF003-004: modeled opposition night, flat horizon</text>',
        f'<defs><clipPath id="plot"><rect x="{left}" y="{top}" width="{plot_width}" height="{plot_height}"/></clipPath></defs>',
    ]
    for alt in (-30, 0, 30, 60, 90):
        py = y(alt)
        out.append(f'<path d="M {left} {py:.1f} h {plot_width}" stroke="#ddd"/>')
        out.append(f'<text x="28" y="{py+4:.1f}" font-family="sans-serif" font-size="12">{alt}°</text>')
    for key, color, label in [
        ("uranus_apparent_alt_deg", "#1a5bba", "Uranus (apparent)"),
        ("sun_geometric_alt_deg", "#d17a00", "Sun (geometric)"),
        ("moon_apparent_alt_deg", "#666666", "Moon (apparent)"),
    ]:
        points = " ".join(
            f'{x(float(row["hours_after_sunset"])):.1f},{y(float(row[key])):.1f}'
            for row in samples
        )
        out.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2" clip-path="url(#plot)"/>')
        legend_y = 355 + 17 * len([item for item in out if 'data-legend="yes"' in item])
        out.append(f'<text data-legend="yes" x="65" y="{legend_y}" fill="{color}" font-family="sans-serif" font-size="12">{label}</text>')
    out.append(f'<path d="M {left} {y(threshold):.1f} h {plot_width}" stroke="#b62929" stroke-dasharray="6 4"/>')
    out.append(f'<text x="460" y="{y(threshold)-5:.1f}" fill="#b62929" font-family="sans-serif" font-size="12">conditional extinction threshold {threshold:.2f}°</text>')
    out.append(f'<text x="620" y="370" font-family="sans-serif" font-size="12">Hours after sunset (model UT1)</text>')
    for hour in range(math.ceil(duration) + 1):
        if hour <= duration:
            out.append(f'<text x="{x(hour)-4:.1f}" y="350" font-family="sans-serif" font-size="11">{hour}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main() -> None:
    opposition = a.SearchRelativeLongitude(BODY, 0, a.Time.Make(-971, 1, 1, 0, 0, 0))
    pole = a.RotationAxis(BODY, opposition).north
    helio = a.HelioVector(BODY, opposition)
    geo = a.GeoVector(BODY, opposition, False)
    magnitude, latitude = photometry(helio, geo, pole)
    instantaneous = a.Illumination(BODY, opposition)
    instantaneous_mag, _ = photometry(instantaneous.hc, instantaneous.gc, pole)
    with (HERE / "de441_vectors.csv").open(newline="", encoding="utf-8") as stream:
        vectors = {row["origin"]: row for row in csv.DictReader(stream)}
    reference = {
        origin: a.Vector(*(float(row[f"{axis}_au"]) for axis in "xyz"), opposition)
        for origin, row in vectors.items()
    }
    if any(abs(float(row["jd_tdb"]) - (opposition.tt + 2451545)) > 1e-6 for row in vectors.values()):
        raise ValueError("DE441 vector sample does not match the modeled opposition TT")
    reference_mag, _ = photometry(reference["Sun"], reference["Earth"], pole)
    separation = a.AngleBetween(instantaneous.gc, reference["Earth"])

    rise = require_time(a.SearchRiseSet(BODY, OBSERVER, a.Direction.Rise, opposition, -1.5), "Uranus rise")
    setting = require_time(a.SearchRiseSet(BODY, OBSERVER, a.Direction.Set, opposition, 1.5), "Uranus set")
    transit = a.SearchHourAngle(BODY, OBSERVER, 0, opposition, -1).time
    sunset = require_time(a.SearchRiseSet(a.Body.Sun, OBSERVER, a.Direction.Set, opposition, -1.5), "sunset")
    sunrise = require_time(a.SearchRiseSet(a.Body.Sun, OBSERVER, a.Direction.Rise, opposition, 1.5), "sunrise")
    dusk = require_time(a.SearchAltitude(a.Body.Sun, OBSERVER, a.Direction.Set, opposition, -1.5, -18), "astronomical dusk")
    dawn = require_time(a.SearchAltitude(a.Body.Sun, OBSERVER, a.Direction.Rise, opposition, 1.5, -18), "astronomical dawn")
    moonset = require_time(a.SearchRiseSet(a.Body.Moon, OBSERVER, a.Direction.Set, opposition, -1.5), "moonset")
    threshold = threshold_altitude(magnitude)
    baseline_threshold = threshold_altitude(5.6)
    bright_start = crossing(rise, transit, threshold)
    bright_end = crossing(transit, setting, threshold)
    dark_start = max(dusk, bright_start, key=lambda time: time.ut)
    dark_end = min(dawn, bright_end, key=lambda time: time.ut)
    if dark_start.ut >= dark_end.ut:
        raise ValueError("No dark-sky interval satisfying the extinction threshold")
    if not sunset.ut < dusk.ut < moonset.ut < transit.ut < opposition.ut < dawn.ut < sunrise.ut:
        raise ValueError("Unexpected event ordering; review the chosen night")

    near, dschubba = stars_at_opposition(opposition)
    with (HERE / "stars.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(near[0]))
        writer.writeheader()
        writer.writerows(near)
        if dschubba not in near:
            writer.writerow(dschubba)

    samples = []
    duration = (sunrise.ut - sunset.ut) * 24
    count = math.ceil(duration * 6)
    for index in range(count + 1):
        hours = min(index / 6, duration)
        time = sunset.AddDays(hours / 24)
        u = horizontal(BODY, time, a.Refraction.Normal)
        sun = horizontal(a.Body.Sun, time, a.Refraction.Airless)
        moon = horizontal(a.Body.Moon, time, a.Refraction.Normal)
        samples.append({
            "time_ut1": formatted_time(time),
            "hours_after_sunset": f"{hours:.6f}",
            "uranus_azimuth_deg": f"{u.azimuth:.6f}",
            "uranus_apparent_alt_deg": f"{u.altitude:.6f}",
            "sun_geometric_alt_deg": f"{sun.altitude:.6f}",
            "moon_apparent_alt_deg": f"{moon.altitude:.6f}",
            "uranus_extincted_mag": f"{magnitude + K * airmass(u.altitude):.6f}" if u.altitude > 0 else "",
        })
    with (HERE / "night.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(samples[0]))
        writer.writeheader()
        writer.writerows(samples)
    (HERE / "night.svg").write_text(svg_plot(samples, threshold), encoding="utf-8")

    events = [("rise", rise), ("sunset", sunset), ("astronomical dusk", dusk),
              ("moonset", moonset), ("culmination", transit), ("opposition", opposition),
              ("astronomical dawn", dawn), ("sunrise", sunrise), ("set", setting)]
    event_rows = []
    for name, time in events:
        u = horizontal(BODY, time, a.Refraction.Normal)
        sun = horizontal(a.Body.Sun, time, a.Refraction.Airless)
        moon = horizontal(a.Body.Moon, time, a.Refraction.Normal)
        event_rows.append((name, time, u, sun, moon))
    with (HERE / "events.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["event", "time_ut1", "uranus_azimuth_deg", "uranus_apparent_alt_deg",
                         "sun_geometric_alt_deg", "moon_apparent_alt_deg"])
        for name, time, u, sun, moon in event_rows:
            writer.writerow([name, formatted_time(time), f"{u.azimuth:.6f}", f"{u.altitude:.6f}",
                             f"{sun.altitude:.6f}", f"{moon.altitude:.6f}"])
    rise_az = event_rows[0][2].azimuth
    set_az = event_rows[-1][2].azimuth
    moon_fraction = a.Illumination(a.Body.Moon, opposition).phase_fraction
    transit_alt = horizontal(BODY, transit, a.Refraction.Normal).altitude
    opp_alt = horizontal(BODY, opposition, a.Refraction.Normal).altitude

    metrics = [
        ("opposition_ut1", formatted_time(opposition), "model UT1"),
        ("delta_t", f"{(opposition.tt-opposition.ut)*86400:.3f}", "seconds"),
        ("heliocentric_distance", f"{helio.Length():.9f}", "AU"),
        ("geocentric_distance_light_time", f"{geo.Length():.9f}", "AU"),
        ("mean_absolute_planetographic_latitude", f"{latitude:.6f}", "degrees"),
        ("mallama_magnitude_light_time", f"{magnitude:.9f}", "V magnitude"),
        ("mallama_magnitude_geometric", f"{instantaneous_mag:.9f}", "V magnitude"),
        ("de441_magnitude_geometric", f"{reference_mag:.9f}", "V magnitude"),
        ("de441_engine_geometric_direction_difference", f"{separation:.9f}", "degrees"),
        ("de441_engine_geocentric_distance_difference", f"{reference['Earth'].Length()-instantaneous.gc.Length():.9f}", "AU"),
        ("uranus_rise_azimuth", f"{rise_az:.6f}", "degrees from north"),
        ("uranus_set_azimuth", f"{set_az:.6f}", "degrees from north"),
        ("rise_minus_east_axis", f"{angle_difference(rise_az, EAST_AXIS):.6f}", "degrees"),
        ("set_minus_west_axis", f"{angle_difference(set_az, WEST_AXIS):.6f}", "degrees"),
        ("culmination_apparent_altitude", f"{transit_alt:.6f}", "degrees"),
        ("opposition_apparent_altitude", f"{opp_alt:.6f}", "degrees"),
        ("dschubba_angular_separation", f"{float(dschubba['separation_deg']):.6f}", "degrees"),
        ("moon_illuminated_fraction", f"{moon_fraction:.6f}", "fraction"),
        ("threshold_apparent_altitude", f"{threshold:.6f}", "degrees"),
        ("baseline_5_6_threshold_apparent_altitude", f"{baseline_threshold:.6f}", "degrees"),
        ("dark_threshold_start", formatted_time(dark_start), "model UT1"),
        ("dark_threshold_end", formatted_time(dark_end), "model UT1"),
        ("dark_threshold_duration", f"{(dark_end.ut-dark_start.ut)*24:.6f}", "hours"),
        ("extincted_magnitude_opposition", f"{magnitude+K*airmass(opp_alt):.6f}", "V magnitude"),
        ("extincted_magnitude_culmination", f"{magnitude+K*airmass(transit_alt):.6f}", "V magnitude"),
    ]
    with (HERE / "results.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["metric", "value", "unit"])
        writer.writerows(metrics)

    star_lines = [
        f"| {row['name']} | {row['catalog_v_mag']:.2f} | {row['separation_deg']:.2f} |"
        for row in near
    ]
    event_lines = [
        f"| {name} | {formatted_time(time)} | {u.azimuth:.2f} | {u.altitude:.2f} | {sun.altitude:.2f} | {moon.altitude:.2f} |"
        for name, time, u, sun, moon in event_rows
    ]
    report = [
        "# AF003 Amendment 004 — 972 BCE Uranus opposition",
        "",
        "**Status: conditional computational reconstruction; not evidence of intentional observation.**",
        "This is a single retrospectively selected event. No 347-opposition sweep was run.",
        "",
        "## Reproduction and independent spot-check",
        "",
        f"- Astronomy Engine 2.1.19 reproduces the supplied heliocentric-relative-longitude opposition: **{formatted_time(opposition)}**.",
        f"- Sun–Uranus {helio.Length():.9f} AU; Earth–Uranus {geo.Length():.9f} AU using the engine's light-time-corrected, non-aberrated geocentric vector.",
        f"- Mallama–Hilton equation 14, mean absolute planetographic latitude {latitude:.6f}°, gives **V = {magnitude:.6f}** before atmospheric extinction. This reproduces the supplied +5.370828, using the same engine, not an independent ephemeris.",
        f"- The simultaneous geometric engine vectors give V = {instantaneous_mag:.6f}. A separate JPL Horizons DE441 **Uranus barycenter** geometric spot-check at the same numerical JD TDB gives V = {reference_mag:.6f}, with a geocentric direction difference of {separation:.4f}° and distance difference of {reference['Earth'].Length()-instantaneous.gc.Length():+.6f} AU. TT versus TDB differs by milliseconds, not the modeled ancient ΔT. Barycenter vs planet center and geometric vs light-time conventions also differ; this is not an independent full event or visibility solution.",
        f"- Relative to V = 5.600, the modeled outside-atmosphere flux ratio is {10**(0.4*(5.6-magnitude)):.3f} ({(10**(0.4*(5.6-magnitude))-1)*100:.1f}% brighter). This comparison does not account for sky or atmospheric differences.",
        "",
        "## Time and observing assumptions",
        "",
        f"Dates use the proleptic Gregorian calendar and astronomical year −971 = 972 BCE. All event times are modeled UT1, **not historical UTC**. The engine's ΔT = TT−UT1 at opposition is {(opposition.tt-opposition.ut)*86400/3600:.2f} hours; its ancient extrapolation is uncertain. Milliseconds reflect numerical output, not historical precision.",
        "Site 17.80532° N, 91.14111° W, elevation 0 m. The reference horizon is level, unobstructed, with standard refraction. Historical skyline, site elevation, observer location, canopy, weather and ΔT are not measured here. Sunrise/sunset include the solar disk; planetary and lunar rise/set include the engine's standard refraction.",
        "The illustrated north–south axis is 10.5507°/190.5507°; the east–west axis is 101.0191°/281.0191°. All assume map up is north and are not site surveys.",
        "Geometric twilight uses Sun center at −18°. Horizontal planetary positions are topocentric, of-date and aberration-corrected; Uranus and Moon altitudes in the table are apparent, Sun altitude geometric. Azimuths are clockwise from north. Near the zenith, azimuth is particularly sensitive to small changes.",
        "",
        "## Event geometry",
        "",
        "| Event | Model UT1 | Uranus azimuth ° | Uranus apparent altitude ° | Sun geometric altitude ° | Moon apparent altitude ° |",
        "|---|---|---:|---:|---:|---:|",
        *event_lines,
        "",
        f"At rise the modeled bearing differs from illustrated east {EAST_AXIS:.4f}° by **{angle_difference(rise_az, EAST_AXIS):+.2f}°**; at set it differs from illustrated west {WEST_AXIS:.4f}° by **{angle_difference(set_az, WEST_AXIS):+.2f}°**. These axes are map-image estimates, not surveyed physical bearings. The difference is descriptive, not an alignment test with a validated tolerance.",
        f"The planet culminates at apparent altitude **{transit_alt:.2f}°**, almost overhead on the southern side, not low over the southern horizon. At rise the Sun is {event_rows[0][3].altitude:.2f}° geometrically above the flat horizon; at set it is {event_rows[-1][3].altitude:.2f}° above it. Horizon crossings therefore do not imply nighttime naked-eye sightings.",
        "",
        "## Stars",
        "",
        f"Dschubba is approximately **{float(dschubba['separation_deg']):.2f}°** from Uranus at opposition (geocentric angular separation); its geometric altitude is {float(dschubba['altitude_geometric_deg']):.2f}°. The following are the nearest HYG catalog entries with catalog V ≤ 3.5, not a significance test. Stellar positions use linear catalog space-motion propagation from J2000 and precession/nutation; star aberration, parallax at the observer, variable magnitude and ancient-catalog uncertainty are not modeled.",
        "",
        "| Catalog name | Catalog V | Angular separation ° |",
        "|---|---:|---:|",
        *star_lines,
        "",
        "## Conditional visibility",
        "",
        f"The Moon is {moon_fraction*100:.1f}% illuminated at opposition; it sets at {formatted_time(moonset)} in this flat-horizon model. It is below the horizon at opposition and culmination. Illumination alone is not a quantitative moonlight or sky-background model.",
        f"With Kasten–Young 1989 airmass, **k = {K:.2f} mag/airmass**, and an assumed observed limiting magnitude **{LIMIT:.1f}**, V = {magnitude:.4f} reaches the threshold at apparent altitude **{threshold:.2f}°**, compared with {baseline_threshold:.2f}° for the V = 5.6 baseline. Model apparent magnitudes are {magnitude+K*airmass(transit_alt):.2f} at culmination and {magnitude+K*airmass(opp_alt):.2f} at opposition.",
        f"Combining only this threshold with Sun altitude below −18° gives {formatted_time(dark_start)} to {formatted_time(dark_end)} ({(dark_end.ut-dark_start.ut)*24:.2f} hours); the Moon is above the horizon during part of this interval. This is a geometric/extinction screen, **not a detection prediction**. Limiting magnitude and sky brightness vary with moonlight, altitude, observer, atmosphere and obstruction; actual naked-eye visibility is unresolved.",
        "",
        "![Modeled altitudes during the opposition night](night.svg)",
        "",
        "## Reproduce",
        "",
        "From the repository root, install with `python -m pip install -r Results/AF003/004/requirements.txt`, obtain the HYG v4.1 input using `AF003/inputs.py` or its documented catalog URL, then run `python Results/AF003/004/calculate.py` and `python -m unittest discover -s Results/AF003/004 -p \"test_*.py\"`. Run `inputs.py` from the `AF003` directory. The script validates the catalog SHA-256 and writes this report, `results.csv`, `events.csv`, `night.csv`, `stars.csv` and `night.svg`; `de441_vectors.csv` is a fixed external reference snapshot, not an output. The plot is clipped below −30°.",
        "",
        "## Sources and limitations",
        "",
        "- [Mallama and Hilton (2018), equation 14](https://arxiv.org/abs/1808.01973): V-band photometry calibrated to modern observations. Applying it in 972 BCE assumes Uranus's photometric behavior and pole model are applicable; three decimal places are not a validated ancient uncertainty.",
        "- [Astronomy Engine](https://github.com/cosinekitty/astronomy): truncated VSOP-based positions and its ΔT model; a second independent event reconstruction and formal error budget remain outstanding.",
        "- [JPL Horizons geocentric DE441 vector](https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=%277%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27VECTORS%27&CENTER=%27500%40399%27&TLIST=%271366454.1808907592%27&OUT_UNITS=%27AU-D%27&REF_SYSTEM=%27ICRF%27&REF_PLANE=%27FRAME%27&CSV_FORMAT=%27YES%27) and [heliocentric vector](https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=%277%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27VECTORS%27&CENTER=%27500%4010%27&TLIST=%271366454.1808907592%27&OUT_UNITS=%27AU-D%27&REF_SYSTEM=%27ICRF%27&REF_PLANE=%27FRAME%27&CSV_FORMAT=%27YES%27); retrieved 2026-12-28. Horizons' default mixed Julian calendar labels the same JD as 972 BCE February 23 TDB, not February 14 proleptic Gregorian UT1.",
        "- [NASA ΔT overview](https://eclipse.gsfc.nasa.gov/help/deltaT.html); [HYG v4.1](https://github.com/astronexus/HYG-Database) (David Nash/Astronexus, CC BY-SA 4.0); [Kasten and Young (1989)](https://doi.org/10.1364/AO.28.004735).",
        "- [Prior illustrated-axis analysis](../001/report.md) and [annual Dschubba analysis](../002/report.md). No surveyed bearings, terrain profile, dated observation, independent event ephemeris or evidence of deliberate targeting is established here.",
        "",
    ]
    (HERE / "report.md").write_text("\n".join(report), encoding="utf-8")
    print(f"Generated {HERE / 'report.md'}")


if __name__ == "__main__":
    main()
