"""Geçmiş dosyasını mevcut satır biçimine çevirir ve güncel sezonla birleştirir."""
import csv
import hashlib
import io
from models.counts import find_team

LEAGUES = {"E0": "Premier League", "SP1": "La Liga", "D1": "Bundesliga", "I1": "Serie A", "F1": "Ligue 1", "T1": "Süper Lig", "TUR": "Süper Lig"}


def _n(v):
    try:
        return int(float(v)) if v not in ("", None) else None
    except ValueError:
        return None


def parse(text: str):
    out = []
    for r in csv.DictReader(io.StringIO(text)):
        league = LEAGUES.get(r.get("Division"))
        if not league or not r.get("FTHome"):
            continue
        key = f"{r['Division']}{r['MatchDate']}{r['HomeTeam']}{r['AwayTeam']}"
        out.append({"id": -int(hashlib.sha1(key.encode()).hexdigest()[:12], 16), "source": "Club-Football-Match-Data", "league": league,
                    "utc_date": f"{r['MatchDate']}T12:00:00+00:00",  # yalnızca tarih güvenilir; saat dilimi belirsiz
                    "status": "FINISHED", "home": r["HomeTeam"], "away": r["AwayTeam"], "ft_home": _n(r["FTHome"]), "ft_away": _n(r["FTAway"]),
                    "ht_home": _n(r.get("HTHome")), "ht_away": _n(r.get("HTAway")), "HS": _n(r.get("HomeShots")), "AS": _n(r.get("AwayShots")),
                    "HST": _n(r.get("HomeTarget")), "AST": _n(r.get("AwayTarget")), "HC": _n(r.get("HomeCorners")), "AC": _n(r.get("AwayCorners")),
                    "HY": _n(r.get("HomeYellow")), "AY": _n(r.get("AwayYellow")), "HR": _n(r.get("HomeRed")), "AR": _n(r.get("AwayRed")),
                    "elo_home": r.get("HomeElo") or None, "elo_away": r.get("AwayElo") or None})
    return out


def merge(base, current):
    """Geçmiş + güncel sezon. Güncel satırlardaki takım adları geçmiş dosyadaki adlara eşlenir; çift maç eklenmez."""
    names = {r["home"] for r in base} | {r["away"] for r in base}
    last = max((r["utc_date"][:10] for r in base), default="")
    out = list(base)
    for r in current:
        if r["utc_date"][:10] > last:
            out.append({**r, "home": find_team(r["home"], names) or r["home"], "away": find_team(r["away"], names) or r["away"]})
    return sorted(out, key=lambda r: r["utc_date"])
