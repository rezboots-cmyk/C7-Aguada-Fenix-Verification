import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("af003_007", HERE / "calculate.py")
assert spec is not None and spec.loader is not None
calculate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(calculate)


class ExtendedEpochTest(unittest.TestCase):
    def test_outputs_and_overlap_with_existing_model(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            # Keep the existing model locations while redirecting generated files.
            with patch.object(calculate, "HERE", output):
                with patch.object(calculate, "load_model", side_effect=lambda path, name:
                                  calculate_original_loader(HERE.parent / path.parent.name / path.name, name)):
                    calculate.main()
            with (output / "stars.csv").open(encoding="utf-8", newline="") as stream:
                stars = list(csv.DictReader(stream))
            with (output / "uranus.csv").open(encoding="utf-8", newline="") as stream:
                planets = list(csv.DictReader(stream))
        self.assertEqual(len(stars), 36)
        self.assertEqual(len(planets), 6)
        thuban = next(row for row in stars if row["bce_year"] == "3000" and row["star"] == "Thuban")
        self.assertEqual(thuban["astronomical_year"], "-2999")
        self.assertEqual(thuban["circumpolar_geometric"], "yes")
        self.assertAlmostEqual(float(thuban["pole_distance_deg"]), 1.14, places=2)
        overlap = next(row for row in stars if row["bce_year"] == "1400")
        self.assertAlmostEqual(float(overlap["dschubba_rising_azimuth_deg_at_minus_0_57"]), 97.822, places=3)
        ancient = planets[0]
        self.assertEqual(ancient["search_start_bce"], "4000")
        self.assertAlmostEqual(float(ancient["outside_atmosphere_v_mag"]), 5.3902, places=4)


calculate_original_loader = calculate.load_model

if __name__ == "__main__":
    unittest.main()
