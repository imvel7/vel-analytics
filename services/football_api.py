"""football-data.org v4 (ücretsiz plan: 10 istek/dk, skorlar gecikmeli)."""
import time
from datetime import datetime, timedelta, timezone
import requests
import streamlit as st
from core import database as db
from core.config import secret

SOURCE, BASE = "football-data.org", "https://api.football-data.org/v4"
CODES = {"PL": "Premier League", "PD": "La Liga", "BL1": "Bundesliga",
         "SA": "Serie A", "FL1": "Ligue 1", "CL": "UEFA Şampiyonlar Ligi"}


def _since(**delta):
    return (datetime.now(timezone.utc) - timedelta(**delta)).isoformat()


def _get(path: str, params: dict):
    token = secret("FOOTBALL_DATA_TOKEN")
    if not token:
        return None, "FOOTBALL_DATA_TOKEN tanımlı değil."
    for attempt in (1, 2):
        recent, error = db.select("api_usage", lambda q: q.eq("source", SOURCE).gte("called_at", _since(minutes=1)))
        if error:
            return None, error
        if len(recent) >= 9:
            return None, "Dakikalık API sınırına yaklaşıldı. Bir dakika sonra deneyin."
        try:
            r = requests.get(BASE + path, params=params, timeout=20,
                             headers={"X-Auth-Token": token})
            code = r.status_code
        except requests.RequestException:
            r, code = None, 0
        db.insert("api_usage", {"source": SOURCE, "endpoint": path, "status_code": code})
        if code == 200:
            return r.json(), None
        if attempt == 1 and (code == 0 or code >= 500):
            time.sleep(2)
            continue
        return None, f"API isteği başarısız (HTTP {code or 'bağlantı yok'})."


def to_row(m: dict, code: str) -> dict:
    score = m.get("score") or {}
    ht, ft = score.get("halfTime") or {}, score.get("fullTime") or {}
    team = lambda side: m[side].get("shortName") or m[side].get("name") or "Belli değil"
    return {"id": m["id"], "source": SOURCE, "league": CODES[code], "utc_date": m["utcDate"],
            "status": m["status"], "home": team("homeTeam"), "away": team("awayTeam"),
            "ht_home": ht.get("home"), "ht_away": ht.get("away"),
            "ft_home": ft.get("home"), "ft_away": ft.get("away"), "fetched_at": _since(),
            "home_crest": m["homeTeam"].get("crest"), "away_crest": m["awayTeam"].get("crest")}


def _save(matches, code=None):
    rows = [to_row(m, code or m["competition"]["code"]) for m in matches]
    return db.upsert("fixtures", rows) if rows else None


@st.cache_data(ttl=120, show_spinner=False)
def sync_window():
    today = datetime.now(timezone.utc).date()
    data, error = _get("/matches", {"competitions": ",".join(CODES),
        "dateFrom": str(today - timedelta(days=1)), "dateTo": str(today + timedelta(days=8))})
    return error or _save(data["matches"])


@st.cache_data(ttl=43200, show_spinner="Sezon fikstürü alınıyor...")
def _season(code: str):
    data, error = _get(f"/competitions/{code}/matches", {})
    if error:
        raise RuntimeError(error)  # hata önbelleğe alınmaz
    error = _save(data["matches"], code)
    if error:
        raise RuntimeError(error)


def sync():
    """Hata mesajı ya da None döndürür."""
    if not secret("FOOTBALL_DATA_TOKEN"):
        return "FOOTBALL_DATA_TOKEN tanımlı değil. Gerçek maç verisi alınamıyor."
    season_error = None
    for code in CODES:
        fresh, error = db.select("api_usage", lambda q: q.eq("endpoint",
            f"/competitions/{code}/matches").gte("called_at", _since(hours=12)).limit(1))
        if error:
            return error
        if not fresh:  # sezon verisi 12 saatte bir
            try:
                _season(code)
            except RuntimeError as e:
                season_error = str(e)
                break  # canlı güncelleme yine de çalışır
    return sync_window() or season_error


def status() -> str:
    if not secret("FOOTBALL_DATA_TOKEN"):
        return "Anahtar eksik"
    last, error = db.select("api_usage", lambda q: q.eq("source", SOURCE).order("id", desc=True).limit(1))
    if error or not last:
        return "Henüz istek yok"
    return "Bağlı" if last[0]["status_code"] == 200 else f"Hata (HTTP {last[0]['status_code']})"


get = _get  # diğer servisler için açık ad
