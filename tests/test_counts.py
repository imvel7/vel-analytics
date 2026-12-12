import unittest
from models import counts, coupon


class CountTests(unittest.TestCase):
    def test_over_prob(self):
        self.assertGreater(counts.over_prob(11, 14, 8.5), counts.over_prob(11, 14, 10.5))
        self.assertTrue(0 < counts.over_prob(4, 4, 4.5) < 1)

    def test_team_names(self):
        self.assertEqual(counts.find_team("Nottingham", {"Nott'm Forest", "Leeds"}), "Nott'm Forest")
        self.assertIsNone(counts.find_team("Galatasaray", {"Leeds"}))

    def test_coupon_needs_two(self):
        result = {"ok": True, "picks": [{"market": "Maç sonucu", "pick": "1", "p": 0.7, "no_bet": None}]}
        self.assertEqual(coupon.suggest([({"name": "A - B"}, result)]), [])
        self.assertEqual(len(coupon.suggest([({"name": "A - B"}, result), ({"name": "C - D"}, result)])), 2)


if __name__ == "__main__":
    unittest.main()


class ReportTests(unittest.TestCase):
    def test_best_line(self):
        self.assertEqual(counts.best_line({8.5: 0.70, 9.5: 0.55, 10.5: 0.30})[1], "ÜST")
        self.assertEqual(counts.best_line({10.5: 0.30})[1], "ALT")
        self.assertIsNone(counts.best_line({9.5: 0.52}))

    def test_profile_needs_data(self):
        self.assertIsNone(counts.profile([], "A", "HC", "AC"))
