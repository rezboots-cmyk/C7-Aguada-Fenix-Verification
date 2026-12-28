import contextlib
import csv
import io
import math
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

import astronomy as a

import calculate


class NorthernSkyTest(unittest.TestCase):
    def test_canopy_geometry_and_axis_intersections(self):
        self.assertAlmostEqual(calculate.canopy_angle(0, 30), 37.835296, places=5)
        self.assertAlmostEqual(calculate.canopy_angle(15, 30), 15.464992, places=5)
        self.assertAlmostEqual(calculate.canopy_angle(15, 500), 0.951023, places=5)
        with self.assertRaises(ValueError):
            calculate.canopy_angle(0, 0)

        latitude = math.radians(calculate.SITE_LATITUDE)
        bearing = math.radians(calculate.NORTH_AXIS)
        for declination in (72.8, 79.94):
            solutions = calculate.altitudes_at_bearing(declination, calculate.NORTH_AXIS)
            self.assertEqual(len(solutions), 2)
            for altitude in solutions:
                h = math.radians(altitude)
                recovered = math.sin(latitude) * math.sin(h) + math.cos(latitude) * math.cos(h) * math.cos(bearing)
                self.assertAlmostEqual(recovered, math.sin(math.radians(declination)), places=12)
        self.assertEqual(calculate.altitudes_at_bearing(83.5, calculate.NORTH_AXIS), [])

    def test_pole_distance_matches_independent_vector_geometry(self):
        polaris = next(row for row in calculate.load_stars() if row["proper"] == "Polaris")
        for year in (1400, 1000, 700):
            time = a.Time.Make(1 - year, 1, 1, 0, 0, 0)
            vector = a.Vector(
                *[float(polaris[axis]) + time.tt / 365.25 * float(polaris["v" + axis]) for axis in "xyz"],
                time,
            )
            pole = a.RotationAxis(a.Body.Earth, time).north
            separation = a.AngleBetween(vector, pole)
            self.assertAlmostEqual(calculate.star_result(polaris, year)["pole_distance_deg"], separation, places=7)

    def test_annual_outputs_and_scope_caveats(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            with patch.object(calculate, "HERE", output), contextlib.redirect_stdout(io.StringIO()):
                calculate.main()
            with (output / "annual.csv").open(newline="", encoding="utf-8") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 701 * 7)
            selected = {(row["star"], int(row["bce_year"])): row for row in rows}
            self.assertEqual(selected[("Polaris", 1400)]["circumpolar_geometric"], "no")
            self.assertEqual(selected[("Polaris", 1000)]["circumpolar_geometric"], "yes")
            self.assertEqual(selected[("Kochab", 1000)]["north_axis_altitudes_deg"], "")
            self.assertEqual(len(selected[("Thuban", 1000)]["north_axis_altitudes_deg"].split(";")), 2)
            self.assertAlmostEqual(float(selected[("Kochab", 1000)]["pole_distance_deg"]), 6.53, places=1)
            with (output / "canopy.csv").open(newline="", encoding="utf-8") as stream:
                canopy = list(csv.DictReader(stream))
            self.assertEqual([row["pole_geometrically_clear"] for row in canopy], ["no", "no", "yes", "yes"])
            report = (output / "report.md").read_text(encoding="utf-8")
            self.assertIn("or natural soil", report)
            self.assertIn("not archaeological proof", report)
            self.assertIn("369.66 days", report)
            self.assertIn("600 years from 1400 to 800 BCE", report)
            self.assertIn("700 years from 1400 to 700 BCE correspond to about 8.33", report)
            self.assertEqual(ET.parse(output / "pole_distances.svg").getroot().tag, "{http://www.w3.org/2000/svg}svg")


if __name__ == "__main__":
    unittest.main()
