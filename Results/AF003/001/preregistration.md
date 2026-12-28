# AF003 Assignment 001 — Preregistration

## Frozen before image measurement and reference-output inspection

- Verification repository source commit: `aa23e7545cee20c6026392c61b6e5162cd4c2e67`
- Branch: `verify/af003-001`
- Environment observed: Windows; Python 3.15.3
- Declared AF003 dependencies: astronomy-engine 2.1.19, NumPy 2.3.5, Pillow 13.0.0
- Source image and catalog must pass the SHA-256 checks in `AF003/inputs.py`.

## Methods

1. Record image dimensions and hash. Fit the two bright map strokes independently using
   (a) a robust linear fit to thresholded, manually bounded pixels and
   (b) principal-axis regression on the same isolated stroke masks.
2. Report the fitted line endpoints in image pixels. Estimate uncertainty by changing
   crop boundaries and grayscale thresholds over a declared neighborhood; test image
   rotations of -1, 0, and +1 degrees and report the unrotated and corrected results.
3. Express map bearings only after identifying the map's north arrow and any grid
   convergence/scaling metadata. Do not use the north arrow to infer the river bearing.
   If georeferenced terrain or survey coordinates are absent, classify geographic
   bearings and skyline angles as unresolved.
4. Use the downloaded image's own coordinate frame for the primary white-line
   perpendicularity test. Define departure as `abs(((east-west) - (north-south)) - 90°)`,
   modulo 180 degrees, with line-fit uncertainty propagated from endpoint/crop variation.
5. Reconstruct solar crossings with a second ephemeris only if its input data,
   time-scale behavior, and ancient-date support can be verified. Report sunrise and
   sunset separately, and keep apparent solar limb/refraction conventions explicit.
   No fitted solar altitude will be treated as an independently measured skyline.
6. For stellar controls, report the full searched catalog, proper-motion/precession
   treatment, angular tolerance, tested axes/epochs and number of candidate matches.
   Include narrower tolerances and the multiple-comparison denominator.
7. Recompute supplied Dresden count arithmetic independently. Arithmetic equality alone
   will not be interpreted as historical transmission.

## Comparison criteria

- Pixel line angle: report to 0.01 degree; measurement uncertainty must include crop and
  threshold sensitivity. Map bearing claims are conditional on verified north reference.
- Axis perpendicularity: compare the measured departure with its propagated 95% interval;
  call a departure resolved only if that interval excludes zero.
- Solar interval: compare forward-computed interval and stated uncertainty with 130 days;
  classify fitted center altitude separately and never as measured terrain.
- Star search: a candidate is descriptive unless its match rate beats predeclared
  neighboring-axis and tolerance controls; report the complete searched denominator.
- Missing georeferencing, terrain, archaeological observer location/phase, or validated
  ancient time conversion is `UNRESOLVED`, not imputed.

No AF003 reference directory, fitted-results file, or claimed numerical output has been
opened or used in this preregistration.
