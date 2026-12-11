"""Oranlar yalnızca test örneğidir, gerçek piyasa verisi değildir."""
import unittest
from datetime import datetime, timezone
from core import betting as b

NOW = datetime(2026, 12, 11, 12, tzinfo=timezone.utc)
FRESH, OLD = "2026-12-11T11:00:00Z", "2026-12-10T11:00:00Z"


class BettingTests(unittest.TestCase):
    def test_math(self):
        self.assertEqual(b.implied(4), 0.25)
        self.assertAlmostEqual(b.ev(0.5, 2.2), 0.10)
        self.assertEqual(b.combined([{"odd": 1.5}, {"odd": 2}]), 3.0)
        self.assertEqual(b.payout(3.0, 100), (300.0, 200.0))
        margin, fair = b.fair_probs({"Üst": 1.9, "Alt": 1.9})
        self.assertAlmostEqual(margin, 0.0526, 3)
        self.assertAlmostEqual(fair["Üst"], 0.5)

    def test_verdicts(self):
        run = lambda p, t=FRESH: b.evaluate(p, 2.2, 0.45, "Orta", None, t, NOW)
        self.assertEqual(run(None), "YETERSİZ VERİ")
        self.assertEqual(run(0.52, OLD), "Oran eski")
        self.assertIn("value bet sayılmaz", run(0.52))
        self.assertIn("çok büyük", run(0.70))

    def test_correlation_and_missing(self):
        picks = [{"match": "A - B", "market": m, "odd": 2, "p": 0.5} for m in ("Gol 2.5", "Karşılıklı gol")]
        self.assertEqual(len(b.correlations(picks)), 1)
        self.assertIsNone(b.combined_probability(picks))
        self.assertIsNone(b.combined_probability([{"match": "x", "p": None}]))

    def test_parse_separates_markets(self):
        fixture = {"id": 7, "home": "Man City", "away": "HSV", "utc_date": FRESH}
        event = {"home_team": "Manchester City", "away_team": "Hamburger SV", "commence_time": FRESH,
                 "bookmakers": [{"title": "T", "last_update": FRESH, "markets": [
                     {"key": "h2h", "outcomes": [{"name": "Draw", "price": 3}]},
                     {"key": "totals", "outcomes": [{"name": "Over", "point": 2.5, "price": 2},
                                                    {"name": "Over", "point": 2.0, "price": 2}]}]}]}
        rows = b.parse_events([event], "L", [fixture])
        self.assertEqual([(r["market"], r["selection"]) for r in rows], [("Maç sonucu", "X"), ("Gol 2.5", "Üst")])


if __name__ == "__main__":
    unittest.main()
