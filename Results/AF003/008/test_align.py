import unittest

from align import ANCHOR, gregorian_jdn, nearest_station


class AlignmentTest(unittest.TestCase):
    def test_proleptic_gregorian_dates_and_leap_rules(self):
        self.assertEqual(gregorian_jdn("4000-04-02 BCE"), 260547)
        self.assertEqual(gregorian_jdn("3999-12-22 BCE"), 261176)
        with self.assertRaises(ValueError):
            gregorian_jdn("4000-02-29 BCE")

    def test_station_wrap_and_signed_offsets(self):
        self.assertEqual(nearest_station(ANCHOR - 1), (583, "morning first appearance", -1))
        self.assertEqual(nearest_station(ANCHOR + 326), (326, "evening first appearance", 0))
        self.assertEqual(nearest_station(ANCHOR + 577), (577, "evening disappearance", 1))


if __name__ == "__main__":
    unittest.main()
