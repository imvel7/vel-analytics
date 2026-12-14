import unittest
from models import evaluation, football, players


class PlayerTests(unittest.TestCase):
    def test_parse_fpl_keeps_missing_and_strings(self):
        boot = {"teams": [{"id": 1, "short_name": "ARS"}], "elements": [
            {"id": 7, "first_name": "A", "second_name": "B", "web_name": "B", "team": 1, "element_type": 4, "minutes": 900,
             "goals_scored": 5, "assists": 2, "expected_goals": "4.35", "expected_assists": None}, {"id": 8, "team": 99}]}
        p, teams = players.parse_fpl(boot)
        self.assertEqual((p[0]["team"], p[0]["pos"], p[0]["xg"], p[0]["xa"]), ("ARS", "Forvet", 4.35, None))
        self.assertEqual((p[1]["team"], p[1]["minutes"]), ("?", None))

    def test_per90(self):
        self.assertAlmostEqual(players.per90(5, 900), 0.5)
        self.assertIsNone(players.per90(1, 90))
        self.assertIsNone(players.per90(None, 900))

    def test_history_parse(self):
        h = players.parse_history({"history": [{"round": 3, "opponent_team": 1, "was_home": True, "minutes": 90, "expected_goals": "0.40"}]}, {1: "ARS"})
        self.assertEqual((h[0]["opp"], h[0]["xg"], h[0]["goals"]), ("ARS", 0.4, None))

    def test_team_analytics(self):
        rows = [{"status": "FINISHED", "utc_date": f"2026-09-{i + 1:02d}T15:00:00+00:00", "home": "A" if i % 2 == 0 else "B",
                 "away": "B" if i % 2 == 0 else "A", "ft_home": 2 if i % 2 == 0 else 0, "ft_away": 0 if i % 2 == 0 else 1,
                 "ht_home": 1 if i % 2 == 0 else 0, "ht_away": 0} for i in range(6)]
        a = football.analytics(rows, "A")
        self.assertEqual((a["n"], a["clean"], a["failed"], a["unbeaten"]), (6, 6, 0, 6))
        self.assertIsNone(football.analytics([], "A"))

    def test_verdict(self):
        self.assertEqual(evaluation.verdict(0.2, 0.3, 20), "Yetersiz örnek")
        self.assertEqual(evaluation.verdict(0.2, 0.3, 150), "Tabanı geçiyor")
        self.assertIn("güvenilmez", evaluation.verdict(0.3, 0.3, 150))


if __name__ == "__main__":
    unittest.main()
