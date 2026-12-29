"""Reproduce the four engine dawn scans and compare saved JPL samples."""
from __future__ import annotations

import csv
import math
from pathlib import Path

import astronomy as a

HERE = Path(__file__).resolve().parent
SITE = a.Observer(17.80532, -91.14111, 0)


def main() -> None:
    with (HERE / "aligned.csv").open(encoding="utf-8", newline="") as stream:
        rows = {row["Uranus_evening_Gregorian"]: row for row in csv.DictReader(stream)}
    with (HERE / "jpl_activation_spotcheck.csv").open(encoding="utf-8", newline="") as stream:
        references = list(csv.DictReader(stream))
    for event in dict.fromkeys(row["reference_uranus_evening"] for row in references):
        source = rows[event]
        activation = int(source["Activation_days_from_GMT584283"]) + 584283
        conjunction = a.SearchRelativeLongitude(a.Body.Venus, 0, a.Time(activation - 2451545 - 80))
        if conjunction is None:
            raise ValueError(f"No inferior conjunction found for {event}")
        local_conjunction_day = math.floor(conjunction.ut + 2451545.5 + SITE.longitude / 360)
        first = None
        for offset in range(41):
            local_day = local_conjunction_day + offset
            start = a.Time(local_day - 2451545 - 0.5 - SITE.longitude / 360)
            dawn = a.SearchAltitude(a.Body.Sun, SITE, a.Direction.Rise, start, 0.5, -6)
            if dawn is None:
                raise ValueError(f"No dawn for {event}, day {local_day}")
            equator = a.Equator(a.Body.Venus, dawn, SITE, True, True)
            altitude = a.Horizon(dawn, SITE, equator.ra, equator.dec, a.Refraction.Airless).altitude
            if altitude >= 5 and first is None:
                first = local_day
            for reference in references:
                if reference["reference_uranus_evening"] != event:
                    continue
                target = activation if reference["check"] == "activation" else activation - 1
                if local_day == target:
                    if abs(dawn.ut + 2451545 - float(reference["engine_dawn_jd_ut1"])) > 1e-7:
                        raise ValueError(f"Engine dawn differs for {event}, {reference['check']}")
                    if abs(altitude - float(reference["engine_venus_alt_deg"])) > 1e-5:
                        raise ValueError(f"Engine altitude differs for {event}, {reference['check']}")
                    if abs(float(reference["jpl_sun_alt_deg"]) + 6) > 0.03:
                        raise ValueError(f"JPL Sun is not close to -6 degrees for {event}")
                    if (float(reference["jpl_venus_alt_deg"]) >= 5) != (local_day == activation):
                        raise ValueError(f"JPL threshold differs for {event}, {reference['check']}")
        if first != activation:
            raise ValueError(f"Linear first-dawn search differs for {event}")
        print(f"{event}: engine linear first dawn agrees; saved JPL boundary sides agree")


if __name__ == "__main__":
    main()
