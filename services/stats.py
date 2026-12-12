"""football-data.co.uk CSV: korner, kart, şut ve Süper Lig skorları."""
import csv
import hashlib
import io
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import requests
import streamlit as st

SOURCE, BASE = "football-data.co.uk", "https://www.football-data.co.uk"
CODES = {"Premier League": "E0", "La Liga": "SP1", "Bundesliga": "D1", "Serie A": "I1",
         "Ligue 1": "F1", "Süper Lig": "T1"}


def parse(text: str, league: str, code: str):
    now, out = datetime.now(timezone.utc).isoformat(), []
    for r in csv.DictReader(io.StringIO(text.lstrip("\ufeff"))):
        if not r.get("HomeTeam") or not r.get("Date") or r.get("Div", code) != code:
            continue
        fmt = "%d/%m/%Y %H:%M" if len(r["Date"]) == 10 else "%d/%m/%y %H:%M"
        when = datetime.strptime(f"{r['Date']} {r.get('Time') or '15:00'}", fmt).replace(tzinfo=ZoneInfo("Europe/London"))
        num = lambda k: int(float(r[k])) if r.get(k) else None
        key = f"{league}{r['Date']}{r['HomeTeam']}{r['AwayTeam']}"
        out.append({"id": -int(hashlib.sha1(key.encode()).hexdigest()[:12], 16), "source": SOURCE, "league": league,
            "utc_date": when.astimezone(timezone.utc).isoformat(), "status": "FINISHED" if r.get("FTHG") else "TIMED",
            "home": r["HomeTeam"], "away": r["AwayTeam"], "ft_home": num("FTHG"), "ft_away": num("FTAG"),
            "ht_home": num("HTHG"), "ht_away": num("HTAG"), "fetched_at": now,
            **{k: num(k) for k in ("HC", "AC", "HY", "AY", "HR", "AR", "HS", "AS", "HST", "AST")}})
    return out


@st.cache_data(ttl=21600, show_spinner="İstatistikler alınıyor...")
def _download(url: str):
    r = requests.get(url, timeout=20)
    r.raise_for_status()  # hata önbelleğe alınmaz
    return r.content.decode("utf-8-sig", errors="replace")


def season(league: str, back: int = 0):
    """(satırlar, hata). Sezon ağustosta başlar; back=1 önceki sezon."""
    code = CODES.get(league)
    if not code:
        return [], "Bu organizasyon için istatistik verisi yok."
    today = datetime.now(timezone.utc)
    year = today.year % 100 - (today.month < 7) - back
    try:
        return parse(_download(f"{BASE}/mmz4281/{year}{year + 1}/{code}.csv"), league, code), None
    except Exception:
        return [], "İstatistik kaynağına şu an ulaşılamıyor."


def super_lig():
    """Süper Lig: oynanmış ve yaklaşan maçlar."""
    played, error = season("Süper Lig")
    try:
        coming = parse(_download(f"{BASE}/fixtures.csv"), "Süper Lig", "T1")
    except Exception:
        coming = []
    done = {r["id"] for r in played}
    return played + [r for r in coming if r["id"] not in done], error


def history(league: str, seasons: int = 4):
    """Son sezonların birleşimi (H2H için). Ulaşılamayan sezon atlanır."""
    rows = []
    for back in range(seasons):
        part, _ = season(league, back)
        rows += part
    return rows
