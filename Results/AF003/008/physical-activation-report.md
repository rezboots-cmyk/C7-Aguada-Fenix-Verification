# VS CODE AI — C7 AF003 physical activation and recurrence check

**Status:** Source reproduction passed; four activation boundaries spot-checked with JPL Horizons DE441. Exploratory counts are not tests of historical intent or statistical significance.

## 1. Executed source verification

The separately supplied C7 activation source specifies a Venus Morning Star proxy: the first local-mean-solar dawn after inferior conjunction when airless Venus altitude is at least 5° at the rising Sun's −6° altitude, at 17.80532° N, 91.14111° W. This is a chosen proxy, not a demonstration of unaided visibility.

To leave the original source untouched, `verify.py`, `c7.py`, the reference CSV and the Uranus intermediate were copied into a separate local working folder; their SHA-256 hashes were checked against the originals. With `astronomy-engine==2.1.19`, the supplied `verify.py` **passed all 3,261 rows**, including 3 same-day cases. `verify.py` runs `c7.py` and writes its output in that copy. The original source package is not included in this repository, so this source-level verification cannot be independently rerun from this repository alone. It reproduces the supplied reference using the same model; it does not independently validate the model or reproduce the Uranus sky sweep.

The source's `first` function binary-searches days 0–40 after conjunction and assumes a single upward threshold crossing. Separately, a linear scan of every dawn in that interval reproduced its first qualifying day for **four selected activations**, not all 2,066 activations. The source's Uranus rows are one selected transit near new moon for each opposition; they are not a complete list of possible observing nights.

## 2. Independent JPL boundary spot-check

For four selected C7 activations, Horizons DE441 topocentric airless Venus and Sun elevations were requested at the engine-computed UT1 dawn on the selected date and the previous local date. JPL's Venus elevation lies below 5° at all four preceding dawns and above 5° at all four selected dawns:

| Uranus row used to select activation | Modeled Venus activation | Engine Venus prior → selected | JPL Venus prior → selected | JPL Sun prior → selected |
|---|---|---:|---:|---:|
| 1309-02-12 BCE | 1310-11-27 BCE | 4.6276° → 6.1862° | 4.7098° → 6.2662° | −5.9782° → −5.9785° |
| 1215-03-24 BCE | 1215-03-24 BCE | 4.2991° → 5.2974° | 4.1910° → 5.1936° | −6.0044° → −6.0040° |
| 927-08-16 BCE | 928-12-31 BCE | 4.7126° → 6.2127° | 4.7155° → 6.2130° | −5.9949° → −5.9953° |
| 909-11-23 BCE | 910-07-31 BCE | 4.7257° → 6.2374° | 4.7467° → 6.2578° | −5.9821° → −5.9824° |

These are **JPL altitudes at the engine's dawn times**, not independently solved JPL −6° dawns or independent conjunction searches. The JPL Sun elevations differ from −6° by up to 0.0218°. The 1215 BCE selected Venus altitude is only about 0.19° above 5° in the JPL sample, so this is not a robust error margin. A full JPL first-qualifying-dawn search, consistent time-scale treatment and sensitivity analysis remain necessary. UT1 is not historical UTC; ancient ΔT and Earth-orientation uncertainty remain unresolved. The source's event definition and its threshold are not validated as evidence of actual sightings.

Saved JPL inputs and outputs: [jpl_activation_spotcheck.csv](jpl_activation_spotcheck.csv). Observer: geodetic longitude −91.14111°, latitude 17.80532°, elevation 0 km; UT1, airless apparent center, JDTL type JD, Horizons quantity 4. [Venus query](https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=%27299%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27coord%40399%27&COORD_TYPE=%27GEODETIC%27&SITE_COORD=%27-91.14111%2C17.80532%2C0%27&TLIST=%271277736.9893911732%2C1277737.9887488238%2C1243287.0017038416%2C1243288.0021277037%2C1382844.0135267212%2C1382845.0137582582%2C1389264.9685472550%2C1389265.9688623333%27&TLIST_TYPE=%27JD%27&TIME_TYPE=%27UT%27&CAL_FORMAT=%27JD%27&QUANTITIES=%274%27&APPARENT=%27AIRLESS%27&CSV_FORMAT=%27YES%27) and [Sun query](https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=%2710%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27coord%40399%27&COORD_TYPE=%27GEODETIC%27&SITE_COORD=%27-91.14111%2C17.80532%2C0%27&TLIST=%271277736.9893911732%2C1277737.9887488238%2C1243287.0017038416%2C1243288.0021277037%2C1382844.0135267212%2C1382845.0137582582%2C1389264.9685472550%2C1389265.9688623333%27&TLIST_TYPE=%27JD%27&TIME_TYPE=%27UT%27&CAL_FORMAT=%27JD%27&QUANTITIES=%274%27&APPARENT=%27AIRLESS%27&CSV_FORMAT=%27YES%27). Retrieved 2026-12-28. JPL's default mixed Julian/Gregorian calendar differs from the proleptic Gregorian labels used above; numerical JD identifies each instant.

## 3. Physical activation counts, independent of fixed Dresden projection

For each supplied Uranus row, “physical phase” below means integer days since the source's most recent modeled Venus activation. The chosen −42 and +42 tests are exploratory, as are 194, 278, and the 80–88-year interval; they were not preregistered. No probabilities are inferred.

| Measurement across 3,261 rows | Count |
|---|---:|
| On modeled activation day 0 | 3 |
| On modeled activation day 8 | 3 |
| Exactly 42 days after preceding activation | 5 |
| Exactly 42 days before next activation | 4 |
| Same activation with selected Uranus events both 42 days before and 42 days after | 0 |
| Physical phase 194 | 5 |
| Physical phase 278 | 8 |
| Cross-pairs of phase 194 and phase 278 | 40 |
| Those cross-pairs separated by 80–88 mean Gregorian years | 0 |

The 80–88-year range is an exploratory tolerance around 84 years, with year length 365.2425 days. Every pair of 194 and 278 phases has a numerical difference of 84 **phase days by construction**, regardless of its actual date separation. The all-pairs count treats each selected Uranus row as an event and does not imply 40 independent observations.

For the four previously highlighted dates, the physical C7 activation days are respectively **77, 430, 169, and 486**, not the fixed Dresden phases 194, 547, 278, and 8. In particular, 1140 BCE is **not** physical activation day 8; the 1309/1224 BCE physical phases differ by **92 days**, not 84. The modeled 1215-03-24 BCE Uranus evening is one of the three same-calendar-day activation cases, not proof of simultaneous visibility or an ancient observation.

These sampled rows and selected patterns do not provide a valid significance estimate. A defensible follow-up needs a prespecified statistic and null model retaining the source event-selection rules, cycle variability, chronological dependence and multiple testing; independent JPL boundary checks should be expanded, with plausible ΔT, twilight, horizon, atmospheric and visibility assumptions.

## Reproduce

With the previously generated [aligned.csv](aligned.csv), run `python physical_check.py` and `python -m unittest -v test_align test_physical_check` from this folder. With `astronomy-engine==2.1.19` available, run `python check_dawn_samples.py` to reproduce the four model linear scans and compare them with the saved JPL values; this check does not query JPL. The JPL query links above support independent retrieval.

The originally supplied source files were not changed during verification.
