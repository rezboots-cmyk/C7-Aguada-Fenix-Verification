# AF003 Amendment 004 — 972 BCE Uranus opposition

**Status: conditional computational reconstruction; not evidence of intentional observation.**
This is a single retrospectively selected event. No 347-opposition sweep was run.

## Reproduction and independent spot-check

- Astronomy Engine 2.1.19 reproduces the supplied heliocentric-relative-longitude opposition: **-000971-02-14T09:25:23.419 UT1**.
- Sun–Uranus 18.281352171 AU; Earth–Uranus 17.280587484 AU using the engine's light-time-corrected, non-aberrated geocentric vector.
- Mallama–Hilton equation 14, mean absolute planetographic latitude 20.245575°, gives **V = 5.370828** before atmospheric extinction. This reproduces the supplied +5.370828, using the same engine, not an independent ephemeris.
- The simultaneous geometric engine vectors give V = 5.370828. A separate JPL Horizons DE441 **Uranus barycenter** geometric spot-check at the same numerical JD TDB gives V = 5.371263, with a geocentric direction difference of 0.0090° and distance difference of +0.001753 AU. TT versus TDB differs by milliseconds, not the modeled ancient ΔT. Barycenter vs planet center and geometric vs light-time conventions also differ; this is not an independent full event or visibility solution.
- Relative to V = 5.600, the modeled outside-atmosphere flux ratio is 1.235 (23.5% brighter). This comparison does not account for sky or atmospheric differences.

## Time and observing assumptions

Dates use the proleptic Gregorian calendar and astronomical year −971 = 972 BCE. All event times are modeled UT1, **not historical UTC**. The engine's ΔT = TT−UT1 at opposition is 6.92 hours; its ancient extrapolation is uncertain. Milliseconds reflect numerical output, not historical precision.
Site 17.80532° N, 91.14111° W, elevation 0 m. The reference horizon is level, unobstructed, with standard refraction. Historical skyline, site elevation, observer location, canopy, weather and ΔT are not measured here. Sunrise/sunset include the solar disk; planetary and lunar rise/set include the engine's standard refraction.
The illustrated north–south axis is 10.5507°/190.5507°; the east–west axis is 101.0191°/281.0191°. All assume map up is north and are not site surveys.
Geometric twilight uses Sun center at −18°. Horizontal planetary positions are topocentric, of-date and aberration-corrected; Uranus and Moon altitudes in the table are apparent, Sun altitude geometric. Azimuths are clockwise from north. Near the zenith, azimuth is particularly sensitive to small changes.

## Event geometry

| Event | Model UT1 | Uranus azimuth ° | Uranus apparent altitude ° | Sun geometric altitude ° | Moon apparent altitude ° |
|---|---|---:|---:|---:|---:|
| rise | -000971-02-14T00:05:07.310 UT1 | 75.24 | 0.01 | 0.13 | 53.45 |
| sunset | -000971-02-14T00:09:17.149 UT1 | 75.56 | 0.82 | -0.83 | 52.48 |
| astronomical dusk | -000971-02-14T01:22:47.222 UT1 | 80.66 | 17.62 | -18.00 | 35.39 |
| moonset | -000971-02-14T04:00:19.310 UT1 | 91.15 | 55.02 | -55.38 | -0.20 |
| culmination | -000971-02-14T06:24:40.748 UT1 | 180.00 | 86.06 | -85.27 | -31.61 |
| opposition | -000971-02-14T09:25:23.419 UT1 | 271.61 | 46.35 | -45.87 | -58.92 |
| astronomical dawn | -000971-02-14T11:22:53.320 UT1 | 279.11 | 18.48 | -18.00 | -53.00 |
| sunrise | -000971-02-14T12:36:18.476 UT1 | 284.16 | 1.61 | -0.83 | -40.83 |
| set | -000971-02-14T12:44:14.918 UT1 | 284.77 | 0.01 | 1.00 | -39.33 |

At rise the modeled bearing differs from illustrated east 101.0191° by **-25.78°**; at set it differs from illustrated west 281.0191° by **+3.75°**. These axes are map-image estimates, not surveyed physical bearings. The difference is descriptive, not an alignment test with a validated tolerance.
The planet culminates at apparent altitude **86.06°**, almost overhead on the southern side, not low over the southern horizon. At rise the Sun is 0.13° geometrically above the flat horizon; at set it is 1.00° above it. Horizon crossings therefore do not imply nighttime naked-eye sightings.

## Stars

Dschubba is approximately **55.51°** from Uranus at opposition (geocentric angular separation); its geometric altitude is 61.78°. The following are the nearest HYG catalog entries with catalog V ≤ 3.5, not a significance test. Stellar positions use linear catalog space-motion propagation from J2000 and precession/nutation; star aberration, parallax at the observer, variable magnitude and ancient-catalog uncertainty are not modeled.

| Catalog name | Catalog V | Angular separation ° |
|---|---:|---:|
| Porrima | 2.74 | 4.11 |
| Minelauva | 3.39 | 9.27 |
| Algorab | 2.94 | 14.32 |
| Gienah | 2.58 | 15.70 |
| Vindemiatrix | 2.85 | 15.77 |
| Spica | 0.98 | 16.97 |
| Heze | 3.38 | 17.10 |
| Denebola | 2.14 | 19.06 |
| 2Eps Crv | 3.02 | 20.94 |
| Kraz | 2.65 | 21.32 |

## Conditional visibility

The Moon is 24.0% illuminated at opposition; it sets at -000971-02-14T04:00:19.310 UT1 in this flat-horizon model. It is below the horizon at opposition and culmination. Illumination alone is not a quantitative moonlight or sky-background model.
With Kasten–Young 1989 airmass, **k = 0.25 mag/airmass**, and an assumed observed limiting magnitude **6.5**, V = 5.3708 reaches the threshold at apparent altitude **12.54°**, compared with 15.94° for the V = 5.6 baseline. Model apparent magnitudes are 5.62 at culmination and 5.72 at opposition.
Combining only this threshold with Sun altitude below −18° gives -000971-02-14T01:22:47.222 UT1 to -000971-02-14T11:22:53.320 UT1 (10.00 hours); the Moon is above the horizon during part of this interval. This is a geometric/extinction screen, **not a detection prediction**. Limiting magnitude and sky brightness vary with moonlight, altitude, observer, atmosphere and obstruction; actual naked-eye visibility is unresolved.

![Modeled altitudes during the opposition night](night.svg)

## Reproduce

From the repository root, install with `python -m pip install -r Results/AF003/004/requirements.txt`, obtain the HYG v4.1 input using `AF003/inputs.py` or its documented catalog URL, then run `python Results/AF003/004/calculate.py` and `python -m unittest discover -s Results/AF003/004 -p "test_*.py"`. Run `inputs.py` from the `AF003` directory. The script validates the catalog SHA-256 and writes this report, `results.csv`, `events.csv`, `night.csv`, `stars.csv` and `night.svg`; `de441_vectors.csv` is a fixed external reference snapshot, not an output. The plot is clipped below −30°.

## Sources and limitations

- [Mallama and Hilton (2018), equation 14](https://arxiv.org/abs/1808.01973): V-band photometry calibrated to modern observations. Applying it in 972 BCE assumes Uranus's photometric behavior and pole model are applicable; three decimal places are not a validated ancient uncertainty.
- [Astronomy Engine](https://github.com/cosinekitty/astronomy): truncated VSOP-based positions and its ΔT model; a second independent event reconstruction and formal error budget remain outstanding.
- [JPL Horizons geocentric DE441 vector](https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=%277%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27VECTORS%27&CENTER=%27500%40399%27&TLIST=%271366454.1808907592%27&OUT_UNITS=%27AU-D%27&REF_SYSTEM=%27ICRF%27&REF_PLANE=%27FRAME%27&CSV_FORMAT=%27YES%27) and [heliocentric vector](https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=%277%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27VECTORS%27&CENTER=%27500%4010%27&TLIST=%271366454.1808907592%27&OUT_UNITS=%27AU-D%27&REF_SYSTEM=%27ICRF%27&REF_PLANE=%27FRAME%27&CSV_FORMAT=%27YES%27); retrieved 2026-12-28. Horizons' default mixed Julian calendar labels the same JD as 972 BCE February 23 TDB, not February 14 proleptic Gregorian UT1.
- [NASA ΔT overview](https://eclipse.gsfc.nasa.gov/help/deltaT.html); [HYG v4.1](https://github.com/astronexus/HYG-Database) (David Nash/Astronexus, CC BY-SA 4.0); [Kasten and Young (1989)](https://doi.org/10.1364/AO.28.004735).
- [Prior illustrated-axis analysis](../001/report.md) and [annual Dschubba analysis](../002/report.md). No surveyed bearings, terrain profile, dated observation, independent event ephemeris or evidence of deliberate targeting is established here.
