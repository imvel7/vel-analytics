import importlib.util
import unittest
from models import history as hm

spec = importlib.util.spec_from_file_location("build_history", "scripts/build_history.py")
bh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bh)

CSV = ("Division,MatchDate,HomeTeam,AwayTeam,FTHome,FTAway,HTHome,HTAway,HomeShots,AwayShots,HomeTarget,AwayTarget,HomeCorners,AwayCorners,HomeYellow,AwayYellow,HomeRed,AwayRed,HomeElo,AwayElo\n"
       "E0,2025-08-16,Man City,Arsenal,2,1,1,0,15,9,6,3,7,4,1,2,0,0,2000,1980\n"
       "T1,2025-08-17,Galatasaray,Rize,3,0,,,,,,,,,,,,,1700,1500\n"
       "XXX,2025-08-17,A,B,1,1,,,,,,,,,,,,,,\n"
       "E0,2026-09-02,Chelsea,Spurs,,,,,,,,,,,,,,,,\n")


class HistoryTests(unittest.TestCase):
    def test_script_filter(self):
        self.assertTrue(bh.keep({"Division": "E0", "MatchDate": "2025-08-16", "FTHome": "2"}))
        self.assertFalse(bh.keep({"Division": "E0", "MatchDate": "2019-08-16", "FTHome": "2"}))  # çok eski
        self.assertFalse(bh.keep({"Division": "XXX", "MatchDate": "2025-08-16", "FTHome": "2"}))  # kapsam dışı lig
        self.assertFalse(bh.keep({"Division": "E0", "MatchDate": "2026-09-02", "FTHome": ""}))  # oynanmamış

    def test_parse_keeps_missing_as_none(self):
        rows = hm.parse(CSV)
        self.assertEqual([r["league"] for r in rows], ["Premier League", "Süper Lig"])
        self.assertEqual((rows[0]["HC"], rows[1]["HC"], rows[1]["ht_home"]), (7, None, None))

    def test_merge_maps_names_and_skips_duplicates(self):
        base = hm.parse(CSV)
        cur = [{"status": "FINISHED", "utc_date": "2025-08-16T14:00:00+00:00", "home": "Man City", "away": "Arsenal", "ft_home": 2, "ft_away": 1},
               {"status": "FINISHED", "utc_date": "2026-12-01T14:00:00+00:00", "home": "Galatasaray SK", "away": "Rize", "ft_home": 1, "ft_away": 0}]
        out = hm.merge([r for r in base if r["league"] == "Süper Lig"], cur)
        self.assertEqual(len(out), 2)  # eski tarihli satır eklenmez, yenisi eklenir
        self.assertEqual(out[-1]["home"], "Galatasaray")


if __name__ == "__main__":
    unittest.main()
