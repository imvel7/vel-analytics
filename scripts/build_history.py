"""Club-Football-Match-Data (MIT; veri: football-data.co.uk ve ClubElo) -> küçük geçmiş dosyası.
Yalnızca altı lig ve son sezonlar tutulur. GitHub Actions ayda bir çalıştırır."""
import csv
import gzip
import io
import sys
import urllib.request
from collections import Counter

URL = "https://raw.githubusercontent.com/xgabora/Club-Football-Match-Data/main/data/Matches.csv"
OUT = "data/history.csv.gz"
CUTOFF = "2021-07-01"  # son 5 sezon
DIVISIONS = {"E0": "Premier League", "SP1": "La Liga", "D1": "Bundesliga", "I1": "Serie A", "F1": "Ligue 1", "T1": "Süper Lig", "TUR": "Süper Lig"}
COLUMNS = ["Division", "MatchDate", "HomeTeam", "AwayTeam", "HomeElo", "AwayElo", "FTHome", "FTAway", "HTHome", "HTAway",
           "HomeShots", "AwayShots", "HomeTarget", "AwayTarget", "HomeCorners", "AwayCorners", "HomeYellow", "AwayYellow", "HomeRed", "AwayRed"]


def keep(row, cutoff=CUTOFF):
    return row.get("Division") in DIVISIONS and (row.get("MatchDate") or "") >= cutoff and bool(row.get("FTHome"))


def main():
    try:
        resp = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "vel-analytics"}), timeout=180)
    except Exception as e:
        sys.exit(f"İndirme başarısız ({type(e).__name__}). Dosya adı veya yolu değişmiş olabilir: {URL}")
    reader = csv.DictReader(io.TextIOWrapper(resp, encoding="utf-8-sig"))
    missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
    if missing:
        sys.exit(f"Beklenen sütunlar yok: {missing}")
    seen, rows = Counter(), []
    for row in reader:
        seen[row.get("Division")] += 1
        if keep(row):
            rows.append({c: row.get(c, "") for c in COLUMNS})
    if not rows:
        sys.exit(f"Hiç satır seçilmedi. Bulunan lig kodları: {dict(seen.most_common(40))}")
    with gzip.open(OUT, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    per = Counter(r["Division"] for r in rows)
    print(f"{len(rows)} satır yazıldı, ligler: {dict(per)}; en yeni maç: {max(r['MatchDate'] for r in rows)}")


if __name__ == "__main__":
    main()
