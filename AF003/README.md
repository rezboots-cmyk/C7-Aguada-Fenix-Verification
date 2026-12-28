# AF003 working calculations

**Preliminary.** For an independent run, read the [assignment](../Assignments/001-AF003.md) first.

From this directory in a fresh Python environment run

```sh
python -m pip install -r requirements.txt
python inputs.py
python axes.py
python west.py
python extra.py
python sky.py
python check.py
```

Compare stdout with the corresponding files in [reference](reference/). inputs.py checks existing files or downloads them and checks SHA-256. The map is a [published figure reproduction](https://cdn.mos.cms.futurecdn.net/VwvN24SRHwjufVS7X98K4B.jpg), not a georeferenced elevation model. The [HYG v4.1 catalog](https://github.com/astronexus/HYG-Database) is credited to David Nash / Astronexus under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Both inputs stay local.

## What we calculated

- axes.py fits white annotation pixels. Assuming image up is north, the long axis is 10.550 degrees east of north and the transverse axis points to 101.019 degrees. The 0.469 degree departure from perpendicular describes the drawing. No river bearing has been measured.
- The model point is 17.80532 N, 91.14111 W at zero elevation. BCE year y maps to astronomical year 1-y. The [archaeological study](https://doi.org/10.1126/sciadv.aea2037) proposes October 17 and February 24 sunrises. The western calculation is a separate retrospective test.
- west.py uses 360 minus west azimuth. extra.py uses eastern azimuth. Each prints BCE year, angle, four interval lengths at center heights of -0.833, 0, 1 and 2 degrees, then the center height fitted to 130 days. Final lines give declinations at two assumed heights. Daily declination interpolation only approximates local events.
- Across 1000, 900 and 800 BCE the fitted western center height is 0.595–0.642 degrees at 281.019 degrees and 1.893–1.941 degrees at 280.6 degrees. Eastern fits at 101.019 degrees are 2.750–2.842 degrees. These heights exclude refraction and solar radius. No skyline was measured.
- sky.py uses half-day sample offsets consistently after correcting the original date-label indexing. Labels are floored model dates. The star screen uses a geometric altitude of -0.57 degrees. Uranus samples at five-day intervals with elongation above 150 degrees are not distinct visibility events.
- check.py starts with 94 catalog stars, applies the declination cut and tests either end of each axis at three epochs. Within 0.5 degrees, 5,115 of 6,001 trial axes from 60 to 120 degrees match at least once. This descriptive coverage depends on the grid. It does not establish a unique Dschubba alignment.
- The proposed Dresden comparison uses 390 = 3 × 130 = 5 × 78 and 780 = 6 × 130 = 10 × 78. These identities predict no bearing by themselves.
