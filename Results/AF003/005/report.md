# AF003 Amendment 005 — Northern sky and hypothetical canopy, 1400–700 BCE

**Status: conditional geometric reconstruction, not archaeological proof of an observatory.**
The sample selection, directions and dates are retrospective. This analysis does not estimate statistical significance or establish intentional targeting.

## Archaeological scope

The 2020 excavation paper describes sample TKA-20670 from beneath Floor 23 of the E Group plaza, dated 1385–1135 BCE. The authors tentatively discuss pre-plateau occupation **or natural soil**; the sample does not itself demonstrate a building, an observatory, continuous occupation or knowledge transmission. Other early deposits likewise need further investigation. The 2020 paper places main-plateau construction around 1000–800 BCE; the 2025 research discusses construction and renovation from about 1050–700 BCE and dates the earliest Floor 23 fill to 1020–935 BCE in its Bayesian analysis. These descriptions should not be collapsed into a claim that all work ended in 800 BCE.
The 1400–700 BCE interval is an exploratory modeling window, not a dated period of observation. The 600 years from 1400 to 800 BCE correspond to about 7.14 Uranus sidereal orbits; the 700 years from 1400 to 700 BCE correspond to about 8.33. Neither count is evidence that observers counted them. Uranus oppositions recur roughly every 369.66 days on average, not every 84 years.

## Method

Site latitude 17.80532° N; north celestial pole geometric altitude 17.81° and azimuth 0° on a flat horizon. The pole is a coordinate point, not itself a visible star. The map-derived northern axis azimuth 10.5507° is an illustrated bearing, not a surveyed architectural direction.
Astronomy Engine 2.1.19 rotates HYG v4.1 space-motion-propagated J2000 positions into the true equator of date, including its precession/nutation model. Each annual sample is January 1, 00 model UT1; astronomical year = 1 − BCE year. The seven named stars are a selected set, not a complete or preregistered search. Proper-motion extrapolation and catalog magnitudes have uncertainties; aberration, stellar parallax, variable magnitude and a second independent star-position model are not included.
Circumpolar means the modeled star remains above an ideal geometric horizon throughout a rotation. It does **not** mean visible continuously: the Sun, atmospheric extinction, clouds, terrain, canopy and lunar light matter. Upper/lower altitudes and axis intersections are geometric, without refraction.

## Angular separation from the pole

| Date | Polaris | Kochab | Thuban | Pherkad |
|---|---:|---:|---:|---:|
| 1400 BCE | 19.31° | 6.73° | 7.85° | 8.88° |
| 1200 BCE | 18.26° | 6.56° | 8.95° | 9.03° |
| 1000 BCE | 17.19° | 6.53° | 10.06° | 9.27° |
| 800 BCE | 16.12° | 6.65° | 11.16° | 9.59° |
| 700 BCE | 15.58° | 6.76° | 11.70° | 9.77° |

For example, at 1400 BCE Polaris is 19.31° from the pole and its geometric lower culmination is -1.51°: it is **not** circumpolar at this site under the flat-horizon definition. At 1000 BCE Kochab is 6.53° from the pole and remains geometrically above the flat horizon; its altitude ranges from 11.27° to 24.34° over a rotation.

![Angular distance from the north celestial pole](pole_distances.svg)

## Northern axis: geometry, not evidence of targeting

A star's azimuth changes during each rotation. The following are the geometric altitudes, if any, at which each star's daily path intersects the **north-facing** azimuth 10.5507°. Two altitudes mean two possible crossings at different hour angles; they are not dates or recorded observations. No sunset, darkness, Moon or historical horizon test is applied. A star above the axis azimuth is not necessarily on a physical architectural sightline.

| Date | Polaris | Kochab | Thuban | Pherkad |
|---|---|---|---|---|
| 1400 BCE | 1.51°, 34.68° | none | none | none |
| 1200 BCE | 2.76°, 33.42° | none | none | none |
| 1000 BCE | 4.07°, 32.12° | none | 17.46°, 18.72° | none |
| 800 BCE | 5.42°, 30.76° | none | 13.19°, 22.99° | none |
| 700 BCE | 6.12°, 30.07° | none | 12.05°, 24.14° | none |

In the 1000 BCE sample, Kochab has no intersection with that bearing; Thuban has 2 geometrical intersection(s). Retrospectively choosing a star, year, horizon and alignment tolerance after inspecting a large sky does not demonstrate a planned alignment. Independent surveyed bearings, preregistered controls and dated evidence would be needed.

## Hypothetical canopy

These are the earlier C7 toy assumptions: an observer's eye is 1.7 m above ground or platform, tree tops are 25 m above the same ground datum, and a continuous uniform obstruction is at the specified horizontal distance in the direction considered. The flat-horizon obstruction is max(0, atan2(25 − platform height − 1.7, distance)). This is not a reconstruction of actual ancient trees, elevation, rivers or a measured sightline.

| Scenario | Tree distance | Obstruction | Pole position geometrically clear? |
|---|---:|---:|---|
| Ground | 30 m | 37.84° | no |
| 10 m platform | 30 m | 23.91° | no |
| 15 m platform | 30 m | 15.46° | yes |
| 15 m platform, 500 m distance | 500 m | 0.95° | yes |

Thus the pole point clears the idealized 15 m/30 m obstruction by only 2.34°, while the 10 m/30 m scenario blocks that point. This does **not** mean every star in the pole region is visible. At 1000 BCE, Kochab's upper altitude is 24.34°; its lower altitude is 11.27°. Against a uniform 15 m/30 m barrier it would be geometrically clear during part, not all, of its daily rotation. At the same epoch Polaris reaches 35.00° at upper culmination, showing why pole-point clearance and individual-star clearance are distinct.
A 500 m scenario is a hypothetical vegetation distance, not evidence of a northern river corridor or clearing. Refraction, extinction, limiting magnitude, nighttime, Moon and foliage are not calculated in these canopy comparisons. A real river or wetland must be mapped in the relevant direction and dated; a southern river cannot establish a northern opening.

## Reproduce and inspect

Install `python -m pip install -r Results/AF003/005/requirements.txt`. Obtain `AF003/stars.csv` as documented in `AF003/README.md` (run `inputs.py` from that directory). From the repository root run `python Results/AF003/005/calculate.py` and `python -m unittest discover -s Results/AF003/005 -p "test_*.py"`. The script validates the catalog SHA-256 and writes this report, `annual.csv`, `canopy.csv` and `pole_distances.svg`.

## Sources

- [Inomata et al. (2020), Nature](https://doi.org/10.1038/s41586-020-2343-4), excavation context and chronology; [open PDF](https://pasolibre.grecu.mx/wp-content/uploads/2020/07/41586_2020_2343_opt.pdf).
- [Inomata et al. (2025), Science Advances](https://doi.org/10.1126/sciadv.aea2037), site-wide construction and renovation chronology.
- [Astronomy Engine](https://github.com/cosinekitty/astronomy); [HYG v4.1 catalog](https://github.com/astronexus/HYG-Database), David Nash / Astronexus, CC BY-SA 4.0; [NASA Uranus fact sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/uranusfact.html).
- [Earlier independent image measurements](../001/report.md), [annual star analysis](../002/report.md), and [Uranus opposition analysis](../004/report.md). The image-derived 10.5507° bearing depends on treating image up as north.
