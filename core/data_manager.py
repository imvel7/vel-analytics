from datetime import datetime, time, timedelta, timezone
import pandas as pd
from core import database as db
from core import labels
from core.config import TZ
from services import football_api, stats

STATUS = {"STARTED": "Başladı (canlı skor yok)", "SCHEDULED": "Planlandı", "TIMED": "Planlandı", "IN_PLAY": "Canlı (gecikmeli)",
          "PAUSED": "Devre arası (gecikmeli)", "FINISHED": "Bitti", "POSTPONED": "Ertelendi",
          "SUSPENDED": "Durdu", "CANCELLED": "İptal", "AWARDED": "Hükmen"}
COLUMNS = ["id", "date", "time", "league", "home", "away", "name", "status",
           "state", "score", "half", "source", "updated", "utc", "hc", "ac"]


def today():
    return datetime.now(TZ).date()


def _local(text: str):
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(TZ)


def _score(h, a):
    return "Veri mevcut değil" if h is None or a is None else f"{h}-{a}"


def to_frame(rows: list) -> pd.DataFrame:
    out = []
    for r in rows:
        when = _local(r["utc_date"])
        state = labels.live_state(r["status"], r["utc_date"], datetime.now(timezone.utc))
        out.append({"id": r["id"], "date": when.date(), "time": f"{when:%H:%M}",
            "league": r["league"], "home": r["home"], "away": r["away"],
            "name": f"{r['home']} - {r['away']}", "state": state,
            "status": STATUS.get(state, state),
            "score": _score(r["ft_home"], r["ft_away"]),
            "half": _score(r["ht_home"], r["ht_away"]),
            "source": r["source"], "utc": r["utc_date"], "hc": r.get("home_crest"), "ac": r.get("away_crest"), "updated": f"{_local(r['fetched_at']):%d.%m %H:%M}"})
    return pd.DataFrame(out, columns=COLUMNS)


def load_matches(start=None, end=None):
    """(DataFrame, hata). Varsayılan aralık: dün ile 7 gün sonrası."""
    error = football_api.sync()
    start, end = start or today() - timedelta(days=1), end or today() + timedelta(days=7)
    low = datetime.combine(start, time.min, TZ).isoformat()
    high = datetime.combine(end, time.max, TZ).isoformat()
    rows, db_error = db.select("fixtures", lambda q: q.gte("utc_date", low)
                               .lte("utc_date", high).order("utc_date").limit(1000))
    extra = [r for r in stats.super_lig()[0] if low <= _local(r["utc_date"]).isoformat() <= high]
    return to_frame(sorted(rows + extra, key=lambda r: _local(r["utc_date"]))), error or db_error


def last_matches(team: str, count: int = 5):
    """Kayıtlı bitmiş maçlardan (lig ve Şampiyonlar Ligi) takım formu."""
    played = []
    for side in ("home", "away"):
        rows, _ = db.select("fixtures", lambda q: q.eq(side, team).eq("status", "FINISHED")
                            .order("utc_date", desc=True).limit(count))
        played += rows
    result = []
    for r in sorted(played, key=lambda r: r["utc_date"], reverse=True)[:count]:
        at_home = r["home"] == team
        gf, ga = (r["ft_home"], r["ft_away"]) if at_home else (r["ft_away"], r["ft_home"])
        if gf is None or ga is None:
            continue
        result.append({"Tarih": f"{_local(r['utc_date']):%d.%m}", "Rakip": r["away" if at_home else "home"],
            "Yer": "İç saha" if at_home else "Deplasman", "Atılan": gf, "Yenilen": ga,
            "Sonuç": "G" if gf > ga else "M" if gf < ga else "B"})
    return result


def success_rate(rows: list):
    done = [r for r in rows if r.get("status") in ("won", "lost")]
    if not done:
        return None, 0
    return 100 * sum(r["status"] == "won" for r in done) / len(done), len(done)


def combined_odds(selections: list) -> float:
    total = 1.0
    for s in selections:
        total *= float(s["odd"])
    return round(total, 2) if selections else 0.0


def now():
    return datetime.now(TZ)


def league_history(league: str):
    if league == "Süper Lig":
        rows, error = stats.super_lig()
        return [r for r in rows if r["status"] == "FINISHED"], error
    return db.select("fixtures", lambda q: q.eq("league", league).eq("status", "FINISHED")
                     .order("utc_date").limit(1000))
