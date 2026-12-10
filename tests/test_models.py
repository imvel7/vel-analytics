import unittest
from datetime import datetime, timedelta, timezone
from models import goals, evaluation

START = datetime(2026, 8, 1, tzinfo=timezone.utc)


def league(rounds=60):
    teams = "ABCDEFGH"
    return [{"home": teams[(i + k) % 8], "away": teams[(i + 7 - k) % 8], "status": "FINISHED",
             "utc_date": (START + timedelta(days=i)).isoformat(), "ft_home": 3 if teams[(i + k) % 8] == "A" else i % 2,
             "ft_away": k % 2, "ht_home": 0, "ht_away": 0} for i in range(rounds) for k in range(4)
            if (i + k) % 8 != (i + 7 - k) % 8]


class ModelTests(unittest.TestCase):
    now = START + timedelta(days=61)

    def test_probabilities_sum(self):
        r = goals.predict(league(), "A", "B", self.now)
        for p in r["picks"]:
            self.assertAlmostEqual(sum(p["probs"].values()), 2 if p["market"] == "Çifte şans" else 1, 6)
        self.assertGreater(r["xg"][0], r["xg"][1])

    def test_insufficient_and_stale(self):
        self.assertFalse(goals.predict(league(5), "A", "B", self.now)["ok"])
        self.assertFalse(goals.predict(league(), "A", "B", START + timedelta(days=200))["ok"])
        self.assertFalse(goals.predict(league(), "A", "Yok", self.now)["ok"])

    def test_no_leakage(self):
        cut = START + timedelta(days=40)
        self.assertEqual(goals.predict(league(40), "A", "B", cut)["xg"], goals.predict(league(60), "A", "B", cut)["xg"])

    def test_outcomes(self):
        m = {"status": "FINISHED", "ft_home": 2, "ft_away": 1, "ht_home": 0, "ht_away": 0}
        for market, pick, expected in [("Maç sonucu", "1", True), ("Çifte şans", "X2", False),
                                       ("İlk yarı sonucu", "X", True), ("Gol 2.5", "Üst", True),
                                       ("Karşılıklı gol", "Yok", False)]:
            self.assertEqual(evaluation.outcome(market, pick, m), expected)
        self.assertTrue(evaluation.backtest(league())["Adet"] > 0)


if __name__ == "__main__":
    unittest.main()
