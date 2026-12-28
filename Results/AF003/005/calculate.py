"""Reconstruct selected northern stars and illustrative canopy scenarios."""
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
SITE_LATITUDE = 17.80532
NORTH_AXIS = 10.5507
STAR_NAMES = ("Polaris", "Kochab", "Thuban", "Pherkad", "Yildun", "Dubhe", "Edasich")
TREE_HEIGHT = 25.0
EYE_HEIGHT = 1.7
SAMPLE_YEARS = (1400, 1200, 1000, 800, 700)


class StarResult(TypedDict):
    bce_year: int
    astronomical_year: int
    star: str
    hyg_id: str
    catalog_v_mag: float
    declination_deg: float
    pole_distance_deg: float
    lower_altitude_deg: float
    upper_altitude_deg: float
    circumpolar: bool
    axis_altitudes_deg: list[float]


def canopy_angle(platform_height: float, distance: float) -> float:
    if distance <= 0:
        raise ValueError("Vegetation distance must be positive")
    return max(0.0, math.degrees(math.atan2(TREE_HEIGHT - platform_height - EYE_HEIGHT, distance)))


def altitudes_at_bearing(declination: float, azimuth: float) -> list[float]:
    """Solve the fixed-declination circle's intersections with a vertical azimuth plane."""
    latitude = math.radians(SITE_LATITUDE)
    bearing = math.radians(azimuth)
    p = math.sin(latitude)
    q = math.cos(latitude) * math.cos(bearing)
    radius = math.hypot(p, q)
    ratio = math.sin(math.radians(declination)) / radius
    if not -1 <= ratio <= 1:
        return []
    phase = math.atan2(q, p)
    angle = math.asin(ratio)
    solutions = [math.degrees(angle - phase), math.degrees(math.pi - angle - phase)]
    return sorted(altitude for altitude in solutions if 0 <= altitude <= 90)


def load_stars() -> list[dict[str, str]]:
    if hashlib.sha256(CATALOG.read_bytes()).hexdigest() != CATALOG_SHA256:
        raise ValueError("HYG catalog SHA-256 does not match the AF003 input")
    with CATALOG.open(newline="", encoding="utf-8") as stream:
        stars = [row for row in csv.DictReader(stream) if row["proper"] in STAR_NAMES]
    if {row["proper"] for row in stars} != set(STAR_NAMES):
        raise ValueError("Not all selected named stars were found in the HYG catalog")
    return stars


def star_result(star: dict[str, str], bce_year: int) -> StarResult:
    time = a.Time.Make(1 - bce_year, 1, 1, 0, 0, 0)
    vector = a.Vector(
        *[float(star[axis]) + time.tt / 365.25 * float(star["v" + axis]) for axis in "xyz"],
        time,
    )
    of_date = a.RotateVector(a.Rotation_EQJ_EQD(time), vector)
    declination = a.EquatorFromVector(of_date).dec
    return {
        "bce_year": bce_year,
        "astronomical_year": 1 - bce_year,
        "star": star["proper"],
        "hyg_id": star["id"],
        "catalog_v_mag": float(star["mag"]),
        "declination_deg": declination,
        "pole_distance_deg": 90 - declination,
        "lower_altitude_deg": SITE_LATITUDE + declination - 90,
        "upper_altitude_deg": 90 - abs(SITE_LATITUDE - declination),
        "circumpolar": declination > 90 - SITE_LATITUDE,
        "axis_altitudes_deg": altitudes_at_bearing(declination, NORTH_AXIS),
    }


def csv_row(result: StarResult) -> list[object]:
    return [
        result["bce_year"], result["astronomical_year"], result["star"],
        result["hyg_id"], f'{result["catalog_v_mag"]:.2f}',
        f'{result["declination_deg"]:.6f}', f'{result["pole_distance_deg"]:.6f}',
        f'{result["lower_altitude_deg"]:.6f}', f'{result["upper_altitude_deg"]:.6f}',
        "yes" if result["circumpolar"] else "no",
        ";".join(f"{altitude:.6f}" for altitude in result["axis_altitudes_deg"]),
    ]


def render_svg(results: list[StarResult]) -> str:
    width, height = 840, 420
    left, top, chart_width, chart_height = 65, 35, 610, 325
    colors = {
        "Polaris": "#1559a4", "Kochab": "#b32728", "Thuban": "#248344",
        "Pherkad": "#805aa2", "Yildun": "#bd7600", "Dubhe": "#007d7d",
        "Edasich": "#76523e",
    }
    x = lambda bce: left + (1400 - bce) * chart_width / 700
    y = lambda distance: top + (24 - distance) * chart_height / 24
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="65" y="23" font-family="sans-serif" font-size="16">Selected stars: angular distance from the north celestial pole</text>',
    ]
    for angle in range(0, 25, 4):
        lines.append(f'<path d="M {left} {y(angle):.1f} h {chart_width}" stroke="#ddd"/>')
        lines.append(f'<text x="30" y="{y(angle)+4:.1f}" font-family="sans-serif" font-size="12">{angle}°</text>')
    for year in SAMPLE_YEARS:
        lines.append(f'<text x="{x(year)-15:.1f}" y="378" font-family="sans-serif" font-size="11">{year}</text>')
    for index, name in enumerate(STAR_NAMES):
        points = " ".join(
            f'{x(row["bce_year"]):.1f},{y(row["pole_distance_deg"]):.1f}'
            for row in results if row["star"] == name
        )
        lines.append(f'<polyline points="{points}" fill="none" stroke="{colors[name]}" stroke-width="2"/>')
        lines.append(f'<text x="690" y="{65+index*24}" fill="{colors[name]}" font-family="sans-serif" font-size="12">{name}</text>')
    lines.append(f'<path d="M {left} {y(SITE_LATITUDE):.1f} h {chart_width}" stroke="#555" stroke-dasharray="5 4"/>')
    lines.append('<text x="65" y="405" font-family="sans-serif" font-size="12">BCE year (annual January samples); dashed line = ideal geometric circumpolar boundary</text>')
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def main() -> None:
    stars = load_stars()
    results = [star_result(star, year) for year in range(1400, 699, -1) for star in stars]
    by_name_year = {(row["star"], row["bce_year"]): row for row in results}
    with (HERE / "annual.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow([
            "bce_year", "astronomical_year", "star", "hyg_id", "catalog_v_mag",
            "declination_deg", "pole_distance_deg", "lower_altitude_deg", "upper_altitude_deg",
            "circumpolar_geometric", "north_axis_altitudes_deg",
        ])
        writer.writerows(csv_row(row) for row in results)
    (HERE / "pole_distances.svg").write_text(render_svg(results), encoding="utf-8")

    scenarios = [("Ground", 0, 30), ("10 m platform", 10, 30),
                 ("15 m platform", 15, 30), ("15 m platform, 500 m distance", 15, 500)]
    with (HERE / "canopy.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["scenario", "platform_height_m", "tree_distance_m",
                         "tree_height_m", "eye_height_m", "obstruction_deg", "pole_geometrically_clear"])
        for label, platform, distance in scenarios:
            obstruction = canopy_angle(platform, distance)
            writer.writerow([label, platform, distance, TREE_HEIGHT, EYE_HEIGHT,
                             f"{obstruction:.6f}", "yes" if obstruction < SITE_LATITUDE else "no"])

    pole_distance = [
        f"| {year} BCE | " + " | ".join(
            f'{by_name_year[(name, year)]["pole_distance_deg"]:.2f}°'
            for name in ("Polaris", "Kochab", "Thuban", "Pherkad")
        ) + " |"
        for year in SAMPLE_YEARS
    ]
    axis_rows = []
    for year in SAMPLE_YEARS:
        row = f"| {year} BCE"
        for name in ("Polaris", "Kochab", "Thuban", "Pherkad"):
            positions = by_name_year[(name, year)]["axis_altitudes_deg"]
            values = ", ".join(f"{value:.2f}°" for value in positions) if positions else "none"
            row += f" | {values}"
        axis_rows.append(row + " |")
    canopy_rows = [
        f"| {label} | {distance} m | {canopy_angle(platform, distance):.2f}° | "
        f'{"yes" if canopy_angle(platform, distance) < SITE_LATITUDE else "no"} |'
        for label, platform, distance in scenarios
    ]
    thuban_1000 = by_name_year[("Thuban", 1000)]
    kochab_1000 = by_name_year[("Kochab", 1000)]
    polaris_1400 = by_name_year[("Polaris", 1400)]
    upper_polaris = by_name_year[("Polaris", 1000)]["upper_altitude_deg"]
    report = [
        "# AF003 Amendment 005 — Northern sky and hypothetical canopy, 1400–700 BCE",
        "",
        "**Status: conditional geometric reconstruction, not archaeological proof of an observatory.**",
        "The sample selection, directions and dates are retrospective. This analysis does not estimate statistical significance or establish intentional targeting.",
        "",
        "## Archaeological scope",
        "",
        "The 2020 excavation paper describes sample TKA-20670 from beneath Floor 23 of the E Group plaza, dated 1385–1135 BCE. The authors tentatively discuss pre-plateau occupation **or natural soil**; the sample does not itself demonstrate a building, an observatory, continuous occupation or knowledge transmission. Other early deposits likewise need further investigation. The 2020 paper places main-plateau construction around 1000–800 BCE; the 2025 research discusses construction and renovation from about 1050–700 BCE and dates the earliest Floor 23 fill to 1020–935 BCE in its Bayesian analysis. These descriptions should not be collapsed into a claim that all work ended in 800 BCE.",
        "The 1400–700 BCE interval is an exploratory modeling window, not a dated period of observation. The 600 years from 1400 to 800 BCE correspond to about 7.14 Uranus sidereal orbits; the 700 years from 1400 to 700 BCE correspond to about 8.33. Neither count is evidence that observers counted them. Uranus oppositions recur roughly every 369.66 days on average, not every 84 years.",
        "",
        "## Method",
        "",
        f"Site latitude {SITE_LATITUDE}° N; north celestial pole geometric altitude {SITE_LATITUDE:.2f}° and azimuth 0° on a flat horizon. The pole is a coordinate point, not itself a visible star. The map-derived northern axis azimuth {NORTH_AXIS:.4f}° is an illustrated bearing, not a surveyed architectural direction.",
        "Astronomy Engine 2.1.19 rotates HYG v4.1 space-motion-propagated J2000 positions into the true equator of date, including its precession/nutation model. Each annual sample is January 1, 00 model UT1; astronomical year = 1 − BCE year. The seven named stars are a selected set, not a complete or preregistered search. Proper-motion extrapolation and catalog magnitudes have uncertainties; aberration, stellar parallax, variable magnitude and a second independent star-position model are not included.",
        "Circumpolar means the modeled star remains above an ideal geometric horizon throughout a rotation. It does **not** mean visible continuously: the Sun, atmospheric extinction, clouds, terrain, canopy and lunar light matter. Upper/lower altitudes and axis intersections are geometric, without refraction.",
        "",
        "## Angular separation from the pole",
        "",
        "| Date | Polaris | Kochab | Thuban | Pherkad |",
        "|---|---:|---:|---:|---:|",
        *pole_distance,
        "",
        f"For example, at 1400 BCE Polaris is {polaris_1400['pole_distance_deg']:.2f}° from the pole and its geometric lower culmination is {polaris_1400['lower_altitude_deg']:.2f}°: it is **not** circumpolar at this site under the flat-horizon definition. At 1000 BCE Kochab is {kochab_1000['pole_distance_deg']:.2f}° from the pole and remains geometrically above the flat horizon; its altitude ranges from {kochab_1000['lower_altitude_deg']:.2f}° to {kochab_1000['upper_altitude_deg']:.2f}° over a rotation.",
        "",
        "![Angular distance from the north celestial pole](pole_distances.svg)",
        "",
        "## Northern axis: geometry, not evidence of targeting",
        "",
        "A star's azimuth changes during each rotation. The following are the geometric altitudes, if any, at which each star's daily path intersects the **north-facing** azimuth 10.5507°. Two altitudes mean two possible crossings at different hour angles; they are not dates or recorded observations. No sunset, darkness, Moon or historical horizon test is applied. A star above the axis azimuth is not necessarily on a physical architectural sightline.",
        "",
        "| Date | Polaris | Kochab | Thuban | Pherkad |",
        "|---|---|---|---|---|",
        *axis_rows,
        "",
        f"In the 1000 BCE sample, Kochab has no intersection with that bearing; Thuban has {len(thuban_1000['axis_altitudes_deg'])} geometrical intersection(s). Retrospectively choosing a star, year, horizon and alignment tolerance after inspecting a large sky does not demonstrate a planned alignment. Independent surveyed bearings, preregistered controls and dated evidence would be needed.",
        "",
        "## Hypothetical canopy",
        "",
        "These are the earlier C7 toy assumptions: an observer's eye is 1.7 m above ground or platform, tree tops are 25 m above the same ground datum, and a continuous uniform obstruction is at the specified horizontal distance in the direction considered. The flat-horizon obstruction is max(0, atan2(25 − platform height − 1.7, distance)). This is not a reconstruction of actual ancient trees, elevation, rivers or a measured sightline.",
        "",
        "| Scenario | Tree distance | Obstruction | Pole position geometrically clear? |",
        "|---|---:|---:|---|",
        *canopy_rows,
        "",
        f"Thus the pole point clears the idealized 15 m/30 m obstruction by only {SITE_LATITUDE-canopy_angle(15, 30):.2f}°, while the 10 m/30 m scenario blocks that point. This does **not** mean every star in the pole region is visible. At 1000 BCE, Kochab's upper altitude is {kochab_1000['upper_altitude_deg']:.2f}°; its lower altitude is {kochab_1000['lower_altitude_deg']:.2f}°. Against a uniform 15 m/30 m barrier it would be geometrically clear during part, not all, of its daily rotation. At the same epoch Polaris reaches {upper_polaris:.2f}° at upper culmination, showing why pole-point clearance and individual-star clearance are distinct.",
        "A 500 m scenario is a hypothetical vegetation distance, not evidence of a northern river corridor or clearing. Refraction, extinction, limiting magnitude, nighttime, Moon and foliage are not calculated in these canopy comparisons. A real river or wetland must be mapped in the relevant direction and dated; a southern river cannot establish a northern opening.",
        "",
        "## Reproduce and inspect",
        "",
        "Install `python -m pip install -r Results/AF003/005/requirements.txt`. Obtain `AF003/stars.csv` as documented in `AF003/README.md` (run `inputs.py` from that directory). From the repository root run `python Results/AF003/005/calculate.py` and `python -m unittest discover -s Results/AF003/005 -p \"test_*.py\"`. The script validates the catalog SHA-256 and writes this report, `annual.csv`, `canopy.csv` and `pole_distances.svg`.",
        "",
        "## Sources",
        "",
        "- [Inomata et al. (2020), Nature](https://doi.org/10.1038/s41586-020-2343-4), excavation context and chronology; [open PDF](https://pasolibre.grecu.mx/wp-content/uploads/2020/07/41586_2020_2343_opt.pdf).",
        "- [Inomata et al. (2025), Science Advances](https://doi.org/10.1126/sciadv.aea2037), site-wide construction and renovation chronology.",
        "- [Astronomy Engine](https://github.com/cosinekitty/astronomy); [HYG v4.1 catalog](https://github.com/astronexus/HYG-Database), David Nash / Astronexus, CC BY-SA 4.0; [NASA Uranus fact sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/uranusfact.html).",
        "- [Earlier independent image measurements](../001/report.md), [annual star analysis](../002/report.md), and [Uranus opposition analysis](../004/report.md). The image-derived 10.5507° bearing depends on treating image up as north.",
        "",
    ]
    (HERE / "report.md").write_text("\n".join(report), encoding="utf-8")
    print(f"Generated {HERE / 'report.md'}")


if __name__ == "__main__":
    main()
