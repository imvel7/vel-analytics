"""The Odds API: ücretsiz planda ayda 500 kredi. Bir lig yenileme = 2 kredi."""
import requests
from core import betting, database as db
from core.config import secret
from services import stats

SOURCE = "the-odds-api"
SPORTS = {"Premier League": "soccer_epl", "La Liga": "soccer_spain_la_liga",
          "Bundesliga": "soccer_germany_bundesliga", "Serie A": "soccer_italy_serie_a",
          "Ligue 1": "soccer_france_ligue_one", "UEFA Şampiyonlar Ligi": "soccer_uefa_champs_league",
          "UEFA Avrupa Ligi": "soccer_uefa_europa_league",
          "UEFA Konferans Ligi": "soccer_uefa_europa_conference_league",
          "Süper Lig": "soccer_turkey_super_league"}


def fetch(league: str):
    """(mesaj, hata). Yalnızca yönetici tetikler."""
    key = secret("ODDS_API_KEY")
    if not key:
        return None, "ODDS_API_KEY tanımlı değil."
    try:
        r = requests.get(f"https://api.the-odds-api.com/v4/sports/{SPORTS[league]}/odds", timeout=20,
                         params={"apiKey": key, "regions": "eu", "markets": "h2h,totals", "oddsFormat": "decimal"})
    except requests.RequestException:  # hata metni anahtarı içerebilir, gösterme
        return None, "Oran kaynağına bağlanılamadı."
    left = r.headers.get("x-requests-remaining", "?")
    db.insert("api_usage", {"source": SOURCE, "endpoint": f"{SPORTS[league]} kalan={left}", "status_code": r.status_code})
    if r.status_code != 200:
        return None, f"Oran isteği başarısız (HTTP {r.status_code}). Kalan kredi: {left}"
    fixtures, error = db.select("fixtures", lambda q: q.eq("league", league).in_("status", ["TIMED", "SCHEDULED"])
                                .order("utc_date").limit(1000))
    if league == "Süper Lig":
        fixtures, error = [x for x in stats.super_lig()[0] if x["status"] == "TIMED"], None
    if error:
        return None, error
    rows = betting.parse_events(r.json(), league, fixtures)
    if rows:
        error = db.insert("odds", rows)
    matched = len({x["match_name"] for x in rows if x["fixture_id"]})
    total = len({x["match_name"] for x in rows})
    return f"{len(rows)} oran, {total} maç ({matched} tanesi fikstürle eşleşti). Kalan kredi: {left}", error


def status() -> str:
    if not secret("ODDS_API_KEY"):
        return "Anahtar eksik"
    last, _ = db.select("api_usage", lambda q: q.eq("source", SOURCE).order("id", desc=True).limit(1))
    if not last:
        return "Henüz istek yok"
    ok = "Bağlı" if last[0]["status_code"] == 200 else f"Hata (HTTP {last[0]['status_code']})"
    return f"{ok}, {last[0]['endpoint'].split()[-1]}"
