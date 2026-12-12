import unittest
from models import evaluation, football


def row(i, h, a, hg, ag, ht=(0, 0)):
    return {"status": "FINISHED", "utc_date": f"2026-0{1 + i // 28}-{1 + i % 28:02d}T15:00:00+00:00", "home": h, "away": a,
            "ft_home": hg, "ft_away": ag, "ht_home": ht[0], "ht_away": ht[1], "HC": 5 + i % 4, "AC": 4 + i % 3}


class FootballTests(unittest.TestCase):
    def test_standings(self):
        rows = [row(1, "A", "B", 2, 0), row(2, "B", "C", 1, 1), row(3, "C", "A", 0, 3)]
        t = football.standings(rows)
        self.assertEqual([x["team"] for x in t], ["A", "B", "C"])
        self.assertEqual((t[0]["P"], t[0]["AV"], t[0]["form"]), (6, 5, ["G", "G"]))
        self.assertEqual(sum(x["G"] for x in t), sum(x["M"] for x in t))

    def test_h2h(self):
        self.assertIsNone(football.h2h([], "A", "B"))
        rows = [row(1, "A", "B", 2, 0, (1, 0)), row(2, "B", "A", 1, 1), row(3, "A", "B", 0, 1)]
        h = football.h2h(rows, "A", "B")
        self.assertEqual((h["n"], h["home_wins"], h["draws"], h["away_wins"]), (3, 1, 1, 1))
        self.assertTrue(h["enough"])
        self.assertFalse(football.h2h(rows[:2], "A", "B")["enough"])

    def test_backtest_counts_needs_data(self):
        self.assertIsNone(evaluation.backtest_counts([row(i, "A", "B", 1, 0) for i in range(10)], "Korner"))


if __name__ == "__main__":
    unittest.main()
