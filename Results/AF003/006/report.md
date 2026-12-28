# AF003 targeted checks — ancient timing, Dschubba and northern lidar

**Status: conditional computational and modern-data checks; no ancient observatory established.**

## 1. Opposition time and ΔT sensitivity

The [prior single-opposition reconstruction](../004/report.md) gives a modeled culmination altitude **86.06°**, not 89–90°. At k = 0.25 mag/airmass, the total modeled atmospheric extinction there is about **0.251 mag** (only about 0.001 mag more than at zenith). Its modeled brightness +5.3708 gives a 12.54° threshold with limiting magnitude 6.5; +5.38 gives 12.65°. These magnitudes are not independently validated ancient observations.

The nominal engine ΔT = TT−UT1 is about **6.92 hours**; that is the modeled value, **not its uncertainty**. For illustration, the Morrison–Stephenson 2004 approximation cited by EclipseWise gives a modeled standard error of roughly **623 seconds (10.4 minutes)** at astronomical year −971. It is an old model-dependent estimate, not a proven error bar. The ±1 h and ±6 h cases below are uncalibrated stress tests, not confidence limits.

The opposition's terrestrial time is held fixed and the ΔT model is shifted consistently for all bodies. The engine's pinned internal ΔT function is temporarily overridden and restored; no claim is made about the probability of any offset. Altitudes are at the precise heliocentric-relative-longitude event, not an entire night. The last columns refer to whichever culmination is nearest in TT.

| Case | ΔT offset h | Uranus apparent alt | Sun geometric alt | Moon apparent alt | Nearest transit relative to opposition h | Sun alt at transit |
|---|---:|---:|---:|---:|---:|---:|
| stress -6 h | -6.000 | -35.52° | 36.63° | -3.08° | -9.01 | -85.33° |
| stress -1 h | -1.000 | 32.07° | -31.57° | -58.86° | -4.01 | -85.28° |
| model -1 sigma | -0.173 | 43.88° | -43.39° | -59.41° | -3.18 | -85.27° |
| nominal | +0.000 | 46.35° | -45.87° | -58.92° | -3.01 | -85.27° |
| model +1 sigma | +0.173 | 48.83° | -48.35° | -58.22° | -2.84 | -85.27° |
| stress +1 h | +1.000 | 60.66° | -60.18° | -52.62° | -2.01 | -85.26° |
| stress +6 h | +6.000 | 46.70° | -46.82° | 10.18° | +2.99 | -85.20° |

In the nominal and ±1σ cases the modeled instant occurs in astronomical darkness. The −6 h stress case places that instant in daylight; the nearest culmination is a separate time. In all cases this is only an unobstructed geometry check: atmospheric conditions, canopy, lunar sky brightness and human detection remain unresolved.

## 2. Early Dschubba and an earlier structure

HYG J2000 space motion and Astronomy Engine precession/nutation are reused, not independently reimplemented. Values use January 1 and geometric stellar altitude −0.57°; changing the skyline/refraction changes the azimuth. The interval below corresponds to dated underlying material, not proven dated stellar observations.

| Epoch | Modeled rising azimuth |
|---|---:|
| 1400 BCE | 97.822° |
| 1385 BCE | 97.907° |
| 1200 BCE | 98.967° |
| 1135 BCE | 99.341° |

Thus the suggested roughly 98° is a reasonable model result near 1400–1385 BCE under this altitude assumption. The other four altitude assumptions are in `dschubba.csv`. No orientation for a structure at the earlier layer is established here. An early-star alignment becomes testable only if an independently dated earlier construction and surveyed bearing are found, together with a specified prior prediction; the absence of such a bearing is not a falsification.

## 3. Northern horizon: 2019 lidar, not ancient vegetation

A 2019 [NCALM/OpenTopography lidar dataset](https://doi.org/10.5069/G95B00NF) provides a 0.5 m bare-earth terrain model (DTM) and a highest-hit surface model (DSM). A true-north ray was approximated in UTM zone 15N from **17.80532° N, 91.14111° W** for 0–1000 m at 1 m spacing. This is one approximate map coordinate, not a surveyed observation point. The observer eye is 1.7 m above the **modern DTM**, which already includes present-day platform topography; this is not a 1400 BCE ground or staged-platform reconstruction.

At the selected point the DTM is 48.65 m and DSM 52.24 m (ellipsoidal heights); the modeled eye is 50.35 m. There were no no-data samples along the selected ray. The maximum sampled DTM angle is -0.17° at 511 m; the maximum sampled DSM envelope angle is 61.73° at 1 m. The 17.81° pole direction falls below the DSM envelope at 1 sampled distance(s).

**This does not prove that the pole was blocked or clear.** The controlling surface sample is very close to the observer and highly sensitive to the position and 0.5 m pixels. A DSM is an upper envelope, not a 3-D description of opaque foliage; a canopy return above a ray does not show whether empty space lies beneath it. The ray is only 1 m sampled, one bearing and 1 km long; other distances/directions, occlusions, horizontal accuracy and tree classification require field survey or point-cloud analysis. Modern 2019 vegetation cannot establish the ancient canopy, river course or clearing.

## Reproduce

`python -m pip install -r Results/AF003/006/requirements.txt`; obtain and verify `AF003/stars.csv` as described in `AF003/README.md`. Run `python Results/AF003/006/calculate.py` to use the included numerical lidar snapshot and generate the report and two CSVs; add `--fetch-lidar` to refresh the profile from the public 2019 raster sources using HTTP range requests. Run `python -m unittest discover -s Results/AF003/006 -p "test_*.py"`. Re-fetching may vary if the remote dataset changes and needs network access.

## Sources

- Inomata, T. (2022), *Lidar Survey of Middle Usumacinta Region, Mexico*, NCALM, distributed by OpenTopography, [doi:10.5069/G95B00NF](https://doi.org/10.5069/G95B00NF), CC BY 4.0; modified by sampling the [DTM](https://opentopography.s3.sdsc.edu/raster/MX19_Inomata/MX19_Inomata_be/MxUM_GEG50_3C.tif) and [DSM](https://opentopography.s3.sdsc.edu/raster/MX19_Inomata/MX19_Inomata_hh/MxUM_GEF50_3C.tif) along a northward ray. Retrieved 2026-12-28. Heights refer to IGS-08 ellipsoidal coordinates.
- [EclipseWise uncertainty discussion](https://mail.eclipsewise.com/help/uncertainty.html); [NASA ΔT overview](https://eclipse.gsfc.nasa.gov/help/deltaT.html); [Astronomy Engine](https://github.com/cosinekitty/astronomy).
- [HYG v4.1](https://github.com/astronexus/HYG-Database), David Nash/Astronexus, CC BY-SA 4.0; [image axis measurements](../001/report.md), [prior stellar model](../002/report.md), [northern canopy model](../005/report.md).
