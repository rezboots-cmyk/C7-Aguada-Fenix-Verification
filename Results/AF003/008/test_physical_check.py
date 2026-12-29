import unittest

from physical_check import summarize


def row(reset, phase, cycle=584):
    return {
        "Activation_days_from_GMT584283": str(reset),
        "Evening_days_from_GMT584283": str(reset + phase),
        "Days_since_activation": str(phase),
        "Cycle_days": str(cycle),
    }


class PhysicalCheckTest(unittest.TestCase):
    def test_symmetric_pair_requires_same_actual_reset(self):
        counts = summarize([row(0, 542), row(584, 42), row(1168, 42)])
        self.assertEqual(counts["42_before_next_activation"], 1)
        self.assertEqual(counts["42_after_activation"], 2)
        self.assertEqual(counts["same_reset_with_both_42_day_offsets"], 1)

    def test_84_year_pair_uses_elapsed_days_not_phase_difference(self):
        counts = summarize([row(0, 194), row(30600, 278), row(500, 278)])
        self.assertEqual(counts["all_194_278_pairs"], 2)
        self.assertEqual(counts["194_278_pairs_80_to_88_years"], 1)


if __name__ == "__main__":
    unittest.main()
