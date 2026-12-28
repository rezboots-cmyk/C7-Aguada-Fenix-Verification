import contextlib
import csv
import io
import math
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

import astronomy as a

import calculate


class OppositionTest(unittest.TestCase):
    def test_photometry_and_airmass_use_expected_equations(self):
        time = a.Time.Make(2000, 1, 1, 12, 0, 0)
        pole = a.Vector(0, 0, 1, time)
        sun = a.Vector(2, 0, 0, time)
        earth = a.Vector(3, 0, 0, time)
        magnitude, latitude = calculate.photometry(sun, earth, pole)
        self.assertAlmostEqual(latitude, 0)
        self.assertAlmostEqual(magnitude, 5 * math.log10(6) - 7.110)
        threshold = calculate.threshold_altitude(5.6)
        self.assertAlmostEqual(threshold, 15.936195, places=5)
        self.assertAlmostEqual(5.6 + calculate.K * calculate.airmass(threshold), 6.5)
        with self.assertRaises(ValueError):
            calculate.airmass(0)

    def test_single_event_and_generated_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            shutil.copyfile(calculate.HERE / "de441_vectors.csv", output / "de441_vectors.csv")
            with patch.object(calculate, "HERE", output), contextlib.redirect_stdout(io.StringIO()):
                calculate.main()
            with (output / "results.csv").open(newline="", encoding="utf-8") as stream:
                results = {row["metric"]: row["value"] for row in csv.DictReader(stream)}
            self.assertEqual(results["opposition_ut1"], "-000971-02-14T09:25:23.419 UT1")
            self.assertAlmostEqual(float(results["mallama_magnitude_light_time"]), 5.370827807, places=8)
            self.assertAlmostEqual(float(results["de441_magnitude_geometric"]), 5.371263126, places=8)
            self.assertAlmostEqual(float(results["rise_minus_east_axis"]), -25.780309, places=5)
            self.assertAlmostEqual(float(results["set_minus_west_axis"]), 3.750512, places=5)
            self.assertAlmostEqual(float(results["dschubba_angular_separation"]), 55.506584, places=5)
            self.assertLess(float(results["threshold_apparent_altitude"]), 13)

            with (output / "events.csv").open(newline="", encoding="utf-8") as stream:
                events = {row["event"]: row for row in csv.DictReader(stream)}
            self.assertGreater(float(events["rise"]["sun_geometric_alt_deg"]), 0)
            self.assertGreater(float(events["set"]["sun_geometric_alt_deg"]), 0)
            self.assertLess(float(events["opposition"]["moon_apparent_alt_deg"]), 0)
            self.assertGreater(float(events["culmination"]["uranus_apparent_alt_deg"]), 85)
            with (output / "stars.csv").open(newline="", encoding="utf-8") as stream:
                stars = list(csv.DictReader(stream))
            self.assertEqual(stars[0]["name"], "Porrima")
            self.assertTrue(any(row["hyg_id"] == "78165" for row in stars))
            self.assertIn("not a detection prediction", (output / "report.md").read_text(encoding="utf-8"))
            self.assertEqual(ET.parse(output / "night.svg").getroot().tag, "{http://www.w3.org/2000/svg}svg")


if __name__ == "__main__":
    unittest.main()
