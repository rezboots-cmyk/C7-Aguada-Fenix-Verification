# AF003 Consolidated Verification

## Scope

- AF003-001: independent map-pixel fit was frozen before reference comparison.
- AF003-002: existing annual calculation and bright-star control were rerun once.
- Historical interpretation, terrain and construction dating remain unresolved.

## AF003-001 independent image measurement

| Claim | Independent estimate | Sensitivity | Verdict |
|---|---:|---:|---|
| North-south line | 10.5507 deg | 100.5473-100.5527 deg image direction | CONDITIONAL |
| East-west line | 11.0191 deg | 11.0183-11.0198 deg image direction | CONDITIONAL |
| Departure from perpendicular | 0.4684 deg | 0.0011 deg from preliminary 0.4695 reference | CONDITIONAL |

These are pixel-space values, not georeferenced site bearings.

## AF003-002 annual Dschubba verification

| Altitude | Ancient samples within 0.1/0.25/0.5 deg | Adjacent-year sign bracket | Nearest residual |
|---:|---:|---|---|
| -0.57 deg | 36/90/180 | -835 to -834 (-0.0002840 to 0.0046281 deg) | -835: -0.0002840 deg |
| +0.00 deg | 35/90/179 | -868 to -867 (-0.0003448 to 0.0048730 deg) | -868: -0.0003448 deg |
| +0.50 deg | 36/90/180 | -898 to -897 (-0.0014797 to 0.0046917 deg) | -898: -0.0014797 deg |
| +1.00 deg | 35/89/178 | -928 to -927 (-0.0037147 to 0.0012141 deg) | -927: 0.0012141 deg |
| +2.00 deg | 36/89/152 | -987 to -986 (-0.0018638 to 0.0037228 deg) | -987: -0.0018638 deg |

## Construction-period Dschubba shift

At geometric altitude −0.57°, the modeled rising azimuth changes during the
1050–700 BCE construction interval:

| Year | Modeled azimuth | Residual to 101.019 deg |
|---:|---:|---:|
| 1050 BCE | 99.8191 deg | -1.1999 deg |
| 950 BCE | 100.3843 deg | -0.6347 deg |
| 850 BCE | 100.9382 deg | -0.0808 deg |
| 750 BCE | 101.4933 deg | +0.4743 deg |
| 700 BCE | 101.7652 deg | +0.7462 deg |

The result shifts approximately 1.12 degrees from 1050 to 850 BCE and 1.95
degrees across 1050–700 BCE. This is a gradual precession-driven sky change,
not evidence that the ancient observers necessarily recorded or used it.

## 84-year Dschubba displacement comparison

The annual -0.57 degree series gives approximately:

| BCE year | Modeled rising azimuth |
|---:|---:|
| 920 BCE | 100.548954 deg |
| 836 BCE | 101.018716 deg |

The two samples are 84 years apart and differ by 0.469762 degrees.
Linear interpolation of the annual series gives crossing estimates of:

| Bearing | Estimated crossing |
|---:|---:|
| 100.5507 deg | 919.720 BCE |
| 101.0191 deg | 835.922 BCE |

The crossing interval is 83.798 years, 0.222 years shorter than the
approximate 84.02-year Uranus sidereal period. This is a numerical
correspondence with a fixed candidate altitude and fixed bearings; it is
retrospective and does not establish a second architectural purpose or
dating.

## Amendment 003: interval stability across altitude assumptions

Repeating the linear crossing calculation across the existing altitude
scenarios gives:

| Geometric altitude | 100.5507° crossing BCE | 101.0191° crossing BCE | Interval |
|---:|---:|---:|---:|
| -0.57° | 919.720 | 835.922 | 83.798 years |
| 0° | 953.317 | 868.915 | 84.402 years |
| +0.5° | 982.125 | 898.744 | 83.381 years |
| +1° | 1011.470 | 928.226 | 83.244 years |
| +2° | Outside dataset | 987.648 | Unresolved |

The formula is:

```text
interval = crossings[0] - crossings[1]
uranus_residual = 84.02 - interval
```

The crossing dates vary materially by altitude, while all resolved intervals
remain close to 84 years. The +2° row is unresolved because the 100.5507°
bearing does not cross within the 1050–700 BCE dataset. These are
retrospective sensitivity checks, not evidence of a Uranus-specific
architectural interval.

## 2026 comparison

- -0.57 deg: azimuth 113.7081226 deg, residual 12.6891226 deg
- +0.00 deg: azimuth 113.9069653 deg, residual 12.8879653 deg
- +0.50 deg: azimuth 114.0837119 deg, residual 13.0647119 deg
- +1.00 deg: azimuth 114.2626694 deg, residual 13.2436694 deg
- +2.00 deg: azimuth 114.6273745 deg, residual 13.6083745 deg

## Control and verdict

- The existing annual control reports Dschubba, HYG 78165, as the only crossing of 94 selected stars.
- It reports one star within 0.5 deg and a zero crossing bracket of astronomical 836 to 835.
- 94-star and 351-year statistics are selection-dependent and do not establish intentional targeting.
- The 130-day Dresden arithmetic is exact; no independent rule maps it to a bearing or epoch.
- Terrain, observer position, refraction, canopy, stellar extinction and construction phase remain unresolved.

No preliminary annual report or fitted result was used to generate this verification pass.
