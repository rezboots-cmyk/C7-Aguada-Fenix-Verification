import contextlib
import csv
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import astronomy.astronomy as engine

import calculate


class TargetedChecksTest(unittest.TestCase):
    def test_delta_t_preserves_tt_and_restores_model(self):
        original = engine._DeltaT
        rows = calculate.dt_scenarios()
        self.assertIs(engine._DeltaT, original)
        self.assertEqual(len({row["opposition_tt_days"] for row in rows}), 1)
        by_name = {row["scenario"]: row for row in rows}
        self.assertLess(by_name["nominal"]["sun_geometric_alt_deg"], -18)
        self.assertGreater(by_name["stress -6 h"]["sun_geometric_alt_deg"], 0)
        self.assertLess(abs(by_name["stress +6 h"]["transit_minus_opposition_hours"]), 12)
        self.assertAlmostEqual(by_name["nominal"]["transit_apparent_alt_deg"], 86.06, places=1)

    def test_early_dschubba_uses_bce_years_and_horizon(self):
        rows = calculate.dschubba()
        target = next(row for row in rows if row["bce_year"] == 1385 and row["altitude_deg"] == -0.57)
        self.assertEqual(target["astronomical_year"], -1384)
        self.assertAlmostEqual(target["rising_azimuth_deg"], 97.9065, places=3)
        upper = next(row for row in rows if row["bce_year"] == 1385 and row["altitude_deg"] == 2.0)
        self.assertNotAlmostEqual(target["rising_azimuth_deg"], upper["rising_azimuth_deg"], places=2)

    def test_profile_rejects_missing_data(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "lidar_profile.csv"
            shutil.copyfile(calculate.PROFILE, path)
            with path.open(newline="", encoding="utf-8") as stream:
                rows = list(csv.DictReader(stream))
            rows[10]["dsm_ellipsoid_m"] = ""
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            with patch.object(calculate, "PROFILE", path):
                with self.assertRaisesRegex(ValueError, "no-data"):
                    calculate.profile_summary()

    def test_offline_snapshot_report(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            profile = output / "lidar_profile.csv"
            shutil.copyfile(calculate.PROFILE, profile)
            with (
                patch.object(calculate, "HERE", output),
                patch.object(calculate, "PROFILE", profile),
                patch.object(sys, "argv", ["calculate.py"]),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                calculate.main()
            report = (output / "report.md").read_text(encoding="utf-8")
            self.assertIn("not ancient vegetation", report)
            self.assertIn("not a falsification", report)
            self.assertIn("not its uncertainty", report)
            self.assertTrue((output / "delta_t.csv").exists())
            self.assertTrue((output / "dschubba.csv").exists())


if __name__ == "__main__":
    unittest.main()
