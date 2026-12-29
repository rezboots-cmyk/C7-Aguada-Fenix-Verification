# VS CODE AI — AF003 Amendment 007: Sky reconstruction to 4000 BCE

**Status:** Exploratory model calculations; one planetary vector spot-check against JPL DE441. No 4000 BCE observation site or observatory has been established.

## Question and archaeological context

"6,000 years ago" is interpreted approximately as **4000 BCE**, not 6000 BCE. The hypothesis is that people could have valued a natural viewing location before the monumental complex and that later builders expanded it. These are proposed historical stages, not findings of the calculations.

The [2020 excavation study](https://doi.org/10.1038/s41586-020-2343-4) reported a 1385–1135 BCE sample beneath Floor 23 and considered earlier occupation or natural soil as alternatives. Neither establishes an earlier platform, astronomy, or occupation at Aguada Fénix in 4000 BCE. Research on [human remains from Belize](https://www.science.org/doi/10.1126/sciadv.aba3245) documents early populations in the broader Maya region, not at this site. Cultural continuity or identity across thousands of years cannot be assumed.

## Executed calculations: selected northern sky

Reused the [005 model](../005/calculate.py), with HYG catalog position and linear space motion plus Astronomy Engine precession/nutation, for nine selected epochs at 17.80532° N. Star altitudes are geometric extrema over a rotation, not observations or estimates of actual visibility through canopy. Polar distances are to the north celestial pole; the pole itself remains at 17.81° altitude at this latitude.

| BCE | Thuban distance from pole | Thuban altitude range | Kochab distance from pole | Polaris distance from pole | Dschubba rise azimuth |
|---:|---:|---:|---:|---:|---:|
| 4000 | 6.76° | 11.05–24.56° | 15.50° | 32.01° | 82.56° |
| 3500 | 3.95° | 13.85–21.76° | 13.42° | 29.75° | 85.43° |
| 3000 | 1.14° | 16.67–18.94° | 11.41° | 27.39° | 88.37° |
| 2500 | 1.69° | 16.12–19.49° | 9.55° | 24.95° | 91.34° |
| 2000 | 4.49° | 13.31–22.30° | 7.96° | 22.43° | 94.31° |
| 1500 | 7.29° | 10.52–25.09° | 6.87° | 19.84° | 97.24° |
| 1400 | 7.85° | 9.96–25.65° | 6.73° | 19.31° | 97.82° |
| 1000 | 10.06° | 7.75–27.86° | 6.53° | 17.19° | 100.10° |
| 700 | 11.70° | 6.10–29.51° | 6.76° | 15.58° | 101.77° |

Dschubba uses geometric altitude −0.57° and the [006 calculation](../006/report.md)'s method. It changes by about **19.20°** between the sampled endpoints; the assumed horizon changes individual bearings. Thuban is geometrically circumpolar at every selected epoch; this does not guarantee visibility. The closest Thuban sample above is 3000 BCE, not a search for the exact date of its closest approach. Pherkad results and unrounded model values are in [stars.csv](stars.csv). These are sparse samples, not a probability distribution, and precision shown is not a quantified error bound.

## Executed calculations: six selected Uranus oppositions

The [004 photometric model](../004/calculate.py) was applied to the first modeled opposition after January 1 of each selected proleptic-Gregorian BCE year. Magnitudes are outside the atmosphere; lower values are brighter.

| Search start BCE | Modeled V magnitude |
|---:|---:|
| 4000 | 5.3902 |
| 3000 | 5.3959 |
| 2000 | 5.4654 |
| 1400 | 5.3796 |
| 1000 | 5.6058 |
| 700 | 5.5880 |

These six chosen events span **5.3796–5.6058**, with a sample mean of **5.4708**. The brightest of these six has about **23.2% greater modeled flux** than the faintest. This is not a complete sweep, a long-term range, or a visibility estimate. Actual detection depends on extinction, sky brightness, Moon, canopy and the observer.

The 4000 BCE case has a model ΔT of about **30.08 hours**, not an uncertainty estimate. At this depth in time, extrapolated ΔT and long-term stellar, planetary and photometric models warrant particular caution; no accurate historical observing time or night visibility is established. CSV event times are modeled UT1 in the proleptic Gregorian calendar, **not UTC**.

## Independent spot-check

For the first modeled 4000 BCE opposition, JPL Horizons DE441 geometric **Uranus barycenter** vectors relative to [Earth](https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=%277%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27VECTORS%27&CENTER=%27500%40399%27&TLIST=%27260811.96121188393%27&TLIST_TYPE=%27JD%27&OUT_UNITS=%27AU-D%27&REF_SYSTEM=%27ICRF%27&REF_PLANE=%27FRAME%27&CSV_FORMAT=%27YES%27) and [Sun](https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=%277%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27VECTORS%27&CENTER=%27500%4010%27&TLIST=%27260811.96121188393%27&TLIST_TYPE=%27JD%27&OUT_UNITS=%27AU-D%27&REF_SYSTEM=%27ICRF%27&REF_PLANE=%27FRAME%27&CSV_FORMAT=%27YES%27) at JD 260811.961211884 TDB were compared to the engine at the same numerical JD TT, treating the small TT–TDB difference as negligible for this check. `TLIST_TYPE=JD` is necessary here to prevent Horizons interpreting this small JD as modified JD. Horizons' default mixed Julian/Gregorian calendar labels this instant in 3999 BCE; the model uses a proleptic Gregorian calendar and labels it 4000 BCE.

The geocentric direction difference was approximately **0.00224°**; inserting the JPL vectors into the same photometry formula gives **5.39008**, versus **5.39021** from Astronomy Engine. This is one vector check, not an independent opposition search, independent photometric law, ancient ΔT validation, or verification of human visibility.

## Interval statistics and next evidence

4000–800 BCE spans 3200 years, approximately **38.09** Uranus sidereal periods at 84.02 years each; 4000–700 BCE spans 3300 years, approximately **39.28**. These are duration ratios, not counted observations or evidence of transmitted traditions; Uranus oppositions occur about every 369.66 days on average.

Testing the proposed earlier-site hypothesis requires independently dated occupation or construction **at Aguada Fénix**, stratigraphic evidence and surveyed orientations, plus reconstructed ancient topography and vegetation. Modern lidar vegetation cannot establish ancient sightlines. No 10–15 m platform is assumed to exist in 4000 BCE. A natural, unusually favorable view and later expansion are hypotheses to compare with nonastronomical explanations, not conclusions from these sky positions.

## Reproduce

Install the requirements described in [005](../005/report.md), obtain the checksum-verified HYG input described in [AF003 README](../../../AF003/README.md), then run `python Results/AF003/007/calculate.py` and `python -m unittest discover -s Results/AF003/007 -p "test_*.py"`. The script reuses the 004 and 005 functions and regenerates the two CSV files; this narrative report is maintained separately.
