# AF003 Assignment 001 — Independent Preliminary Report

## Input freeze

- Source commit: `4d34cbe1490ba1e5eb2723e0ad3c06db91bf0f81`
- Map SHA-256: `d0e70069874c6fa6f6db09ff38e1848f6a78024e0f63e50bcab240483a9c3204`
- Star catalog SHA-256: `d9f69fd86bbf90a4e4d52b4c5c53eacfa6dfc0bfdef85bfd94f095e0bebe4ebd`
- Measurement script: `measure_axes.py`
- Pixel data: `independent_axis_measurements.csv`

## Independent estimates

| Claim | Estimate | Sensitivity | Reference | Residual | Verdict |
|---|---:|---:|---:|---:|---|
| North-south image-line fit | 10.5507 deg from +x-modulo sample | 100.5473-100.5527 deg | 10.5495 deg | 0.0012 deg | CONDITIONAL |
| East-west image-line fit | 11.0191 deg from +x-modulo sample | 11.0183-11.0198 deg | 11.0190 deg | 0.0001 deg | CONDITIONAL |
| Departure from perpendicular | 0.4684 deg | crop/threshold sensitivity | 0.4695 deg | -0.0011 deg | CONDITIONAL |

## Limitations

- These are image-pixel fits, not georeferenced bearings.
- The map crop and threshold sensitivity was tested; true north, grid convergence,
  image scale and rotation remain unresolved until source survey coordinates are available.
- The river and structure endpoints were not independently georeferenced.
- No AF003 reference output was opened before these estimates were frozen.

## Scientific verdict

The pixel fit does not establish that the physical site axes are non-perpendicular.
The close alignment with the illustrated 10.5495 and 11.0190 reference values
is numerical replication of the map stroke, not independent archaeological measurement.
