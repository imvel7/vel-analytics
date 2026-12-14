import unittest
from models import team_stats


def g(i, h, a, hg, ag, **extra):
    return {"status": "FINISHED", "utc_date": f"2026-09-{1 + i:02d}T15:00:00+00:00", "home": h, "away": a, "ft_home": hg, "ft_away": ag,
            "ht_home": 1 if hg else 0, "ht_away": 0, "HS": 10, "AS": 8, "HST": 4, "AST": 3, "HC": 6, "AC": 3, "HY": 2, "AY": 1, "HR": 0, "AR": 1, **extra}


class TeamStatsTests(unittest.TestCase):
    def test_advanced(self):
        rows = [g(i, "A", "B", 2, 0) if i % 2 == 0 else g(i, "B", "A", 1, 1) for i in range(6)]
        s = team_stats.advanced(rows, "A")
        self.assertEqual((s["n"], s["clean_sheets"], s["failed_to_score"]), (6, 3, 0))
        self.assertEqual((s["scoring_streak"], s["unbeaten_streak"]), (6, 6))
        self.assertAlmostEqual(s["corners_total"], s["corners_for"] + s["corners_against"])
        self.assertIsNone(team_stats.advanced(rows[:3], "A"))

    def test_missing_columns_stay_none(self):
        rows = [{**g(i, "A", "B", 1, 0), "HS": None, "AS": None} for i in range(6)]
        self.assertIsNone(team_stats.advanced(rows, "A")["shots_pm"])


if __name__ == "__main__":
    unittest.main()
