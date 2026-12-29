# VS CODE AI — C7 Dresden Venus-table and Uranus alignment

**Status:** Exploratory mathematical comparison of supplied modeled dates; no ancient Uranus record or observational tradition established.

## What was compared

The supplied [activation_dates.csv](activation_dates.csv) contains **3,261 modeled Uranus evenings** from 3999 to 700 BCE, paired with modeled Venus activation dates. The subsequent [physical activation check](physical-activation-report.md) documents the source's selection rules and their limits. We did not independently recalculate Venus or Uranus for this fixed-cycle comparison.

The [Dresden Codex Venus table](https://www.user.tu-berlin.de/fuls/Homepage/mayaeng/venus.htm) concerns **Venus**, not an established Uranus table. For this reproducible comparison we select the published historical-base reconstruction **9.9.9.16.0 1 Ahaw 18 K'ayab**, corresponding to 1,364,360 days after the Long Count epoch, under the GMT 584283 correlation. The day count is counted using the file's stated correlation and proleptic Gregorian dates. The codex survives from much later than the dates in the input; its historical interpretation and astronomical anchoring are subjects of scholarship.

We project a **fixed, uncorrected 584-day cycle** backward from that anchor, interpreting its schematic intervals from morning first appearance as follows:

| Days after anchor modulo 584 | Schematic Venus station |
|---:|---|
| 0 | Morning first appearance |
| 236 | Morning disappearance |
| 326 | Evening first appearance |
| 576 | Evening disappearance |

These are idealized codex cycle boundaries, **not calculated Venus events for those BCE dates**. The extrapolation applies no codex corrections or calendar resets; the four millennia of accumulated drift mean it cannot be used to assert the actual position of Venus or historical use of this cycle at Aguada Fénix. Different anchors, correlation choices, correction schemes and window sizes can change the matches.

## Results

| Comparison | All 3,261 input rows | Uranus dates 1000–800 BCE inclusive |
|---|---:|---:|
| Same date as one of four extrapolated stations | 18 | 2 |
| Within 1 day, inclusive | 62 | 4 |
| Within 7 days, inclusive | 287 | 18 |
| Same date as the input's preceding **or next modeled Venus activation** | 3 | 0 |

The 1- and 7-day counts include exact matches. The stations and windows were selected for this exploratory analysis; no statistical significance or evidence of intent is claimed. The rows were preselected as modeled Uranus evenings and are not an unbiased sample of all days. An appropriate null model would need to account for astronomical periodicities, the event-selection procedure, date uncertainty and choices made after seeing the data.

The two exact fixed-cycle matches during the 1000–800 BCE interval:

| Modeled Uranus evening, proleptic Gregorian | Input Maya calendar label | Projected codex station | Input preceding modeled Venus activation | Elapsed days |
|---|---|---|---|---:|
| 927-08-16 BCE | 9 Ok 13 Mol | Evening first appearance | 928-12-31 BCE | 228 |
| 909-11-23 BCE | 1 Kan 17 Mak | Evening disappearance | 910-07-31 BCE | 481 |

These are exact matches **only to the chosen extrapolated arithmetic cycle**. Neither is a same-day modeled Venus activation in the input.

Three input Uranus evenings coincide on the same calendar date with the file's own modeled Venus activation: **2923-10-17 BCE**, **2379-05-12 BCE** and **1215-03-24 BCE**. These are a separate comparison, not exact matches to the selected codex stations. Their date-level coincidence does not show simultaneous nighttime visibility or prove ancient observation.

## Output, validation and reproducibility

[aligned.csv](aligned.csv) retains all input columns and adds the projected phase, nearest station, signed days relative to that station (negative means before), match flags and distance to the nearest modeled Venus activation. Each input date is independently converted using proleptic Gregorian BCE-to-astronomical-year conversion and compared with its GMT day count; all 3,261 activation and evening dates and cycle lengths passed. These checks do **not** validate the astronomy, Maya date labels or ancient sightlines. Source altitudes and magnitudes were carried over unchanged.

Run `python align.py` in this folder with the included input CSV. Run `python -m unittest -v test_align` to check the date conversion, station boundaries and cycle wrap. No external Python packages are needed.

## Sources

- [Venus table overview and reconstructed base date](https://www.user.tu-berlin.de/fuls/Homepage/mayaeng/venus.htm).
- [Dresden Venus table intervals and 65-cycle structure](https://mayan.org/myths/dresden-codex-astronomy/). Sources may differ in interpretation; this report defines the specific anchor and uncorrected extrapolation used.
