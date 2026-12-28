import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import verify_annual


class ReportTest(unittest.TestCase):
    def test_comparison_uses_csv_and_labels_astronomical_years(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "annual.csv"
            with verify_annual.SOURCE.open(newline="", encoding="utf-8") as stream:
                reader = csv.DictReader(stream)
                fields = reader.fieldnames
                rows = list(reader)
            for row in rows:
                if row["year_astronomical"] == "-919" and row["altitude_deg"] == "-0.57":
                    row["azimuth_deg"] = "100.500000"
            with source.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)

            report = root / "report.md"
            with (
                patch.object(verify_annual, "SOURCE", source),
                patch.object(verify_annual, "OUT_REPORT", report),
                patch.object(verify_annual, "OUT_CSV", root / "results.csv"),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                verify_annual.main()
            text = report.read_text(encoding="utf-8")
            self.assertIn("| 920 BCE | 100.500000 deg |", text)
            self.assertIn("| 836 BCE | 101.018716 deg |", text)
            self.assertIn("84 years apart and differ by 0.518716 degrees", text)
            self.assertIn("astronomical -835 to -834 (836 to 835 BCE)", text)
            self.assertIn("| -0.57° | 919.", text)
            self.assertIn("| +2° | Outside dataset | 987.648 | Unresolved |", text)


if __name__ == "__main__":
    unittest.main()
