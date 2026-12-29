# VS CODE AI — AF003 C7 Venus 2025 independent benchmark

**Status:** Executed model-to-model comparison for all 365 dawns in 2025. This checks an experimental geometric rule, not historical observation or the full C7 theory.

## Result

| Quantity | Independently rerun result |
|---|---:|
| Daily classifications agreeing | 365 / 365 |
| Days at or above 5° | 239 |
| Days below 5° | 126 |
| Mean absolute Venus altitude difference | 0.000559128° |
| Maximum absolute Venus altitude difference | 0.001193096° |
| Mean absolute dawn-time difference | 0.031282 seconds |
| Maximum absolute dawn-time difference | 0.117441 seconds |

Both calculated threshold crossings occur on **28 March 2025** (above) and **22 November 2025** (below). The latter is a downward threshold crossing, not a separately defined deactivation rule in the original `c7.py`.

| Date | C7 Venus altitude | DE440 Venus altitude | At least 5°? |
|---|---:|---:|---|
| 27 March | 4.583138° | 4.582360° | No |
| 28 March | 5.660408° | 5.659631° | Yes |
| 21 November | 5.216452° | 5.217046° | Yes |
| 22 November | 4.969753° | 4.970344° | No |

These independently computed altitude differences support the supplied result. The dawn-time figures are from this run's **unrounded model UT1** Julian dates, rather than the supplied CSV's rounded UTC text. The 0.031282 s mean is close to, but does not exactly reproduce, the reported 0.032 s; differing time-scale, precision and Earth-orientation conventions can matter at this level. No uncertainty bounds on the physical time are inferred from the model agreement.

## Method and independent checks

- Astronomy Engine 2.1.19 used the C7 rule's airless Sun-center rising altitude of −6° and airless topocentric Venus altitude, at 17.80532° N, 91.14111° W, 0 m.
- Skyfield 1.55 independently calculated the corresponding airless Sun and Venus positions using the **full JPL DE440 kernel**, not the DE440s file. Direct download of DE440s was unavailable; the full DE440 kernel was obtained from the `naif-de440==2020.12.21.1` package mirror. DE440s is the shortened-date-span distribution of DE440; this run does not claim to have loaded the DE440s file. The full kernel SHA-256 is `a4ce9bf9b3282becc9f4b2ac3cebe03a2ae7599981aabd7265fd8482fff7c4b5`.
- For each of the 365 dates, Skyfield independently solved solar altitude −6° by 28 bisection steps within a ±15-minute bracket around the engine's dawn. The bracket condition and the solar-altitude convergence were checked for every date. The JPL model's own dawn was used to calculate its Venus altitude. A shared bracket is not a shared dawn solution.
- UT1 Julian dates were used consistently for the numerical difference. Skyfield's bundled time tables and Earth-orientation assumptions were used; no measured atmospheric refraction, horizon, weather or human vision model was included.
- Four boundary instants were spot-checked with JPL Horizons, which used **DE441** for these calls. The Skyfield UT1 instants were converted to UTC before querying Horizons. Horizons' Sun altitude was within 0.000012° of −6° and its Venus altitude within about 0.000012° of the full-DE440 Skyfield result in these four checks. This is a separate limited check, not an independent JPL solve for all 365 dawns. [Venus query](https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=%27299%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27coord%40399%27&COORD_TYPE=%27GEODETIC%27&SITE_COORD=%27-91.14111%2C17.80532%2C0%27&TLIST=%272460761.9867857015%2C2460762.9862186611%2C2461000.9934325702%2C2461001.9938075324%27&TLIST_TYPE=%27JD%27&TIME_TYPE=%27UT%27&CAL_FORMAT=%27JD%27&QUANTITIES=%274%27&APPARENT=%27AIRLESS%27&CSV_FORMAT=%27YES%27); [Sun query](https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=%2710%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27coord%40399%27&COORD_TYPE=%27GEODETIC%27&SITE_COORD=%27-91.14111%2C17.80532%2C0%27&TLIST=%272460761.9867857015%2C2460762.9862186611%2C2461000.9934325702%2C2461001.9938075324%27&TLIST_TYPE=%27JD%27&TIME_TYPE=%27UT%27&CAL_FORMAT=%27JD%27&QUANTITIES=%274%27&APPARENT=%27AIRLESS%27&CSV_FORMAT=%27YES%27); retrieved 2026-12-28.
- A separate Skyfield apparent geocentric-conjunction search found 23 March 2025, preceding the 28 March threshold crossing; Astronomy Engine's `SearchRelativeLongitude` also returned 23 March. Their event conventions differ, so their times are not treated as identical definitions.

The supplied [2025 CSV](reference-2025.csv) has the same 365 threshold decisions. Our DE440 Venus altitudes differ from its listed DE440s values by a mean 0.000000642° and maximum 0.000001721°; that comparison alone does not establish how the supplied file was generated.

## Outputs and reproduction

[Independent 365-day results](benchmark-2025-independent.csv) contain unrounded Julian dates, both Venus altitudes, time differences and flags. Install the pinned packages with `python -m pip install -r requirements.txt`, then run `python benchmark_2025.py` from this folder. The `naif-de440` package supplies the kernel; the reference CSV is included here. The output was regenerated byte-for-byte; the four existing focused tests passed.

Original C7 source files were not changed during the benchmark.
