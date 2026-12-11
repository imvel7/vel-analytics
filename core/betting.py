"""Saf hesaplamalar: oran, EV, marj, eşleştirme, korelasyon."""
import re
import unicodedata
from datetime import datetime, timezone
from difflib import SequenceMatcher
from math import exp, factorial, prod

MODEL_VALIDATED = False  # geriye dönük test yeterli kanıt vermeden True yapılmaz
STALE_HOURS = 6


def implied(odd):
    return 1 / odd


def ev(p, odd):
    return p * odd - 1


def payout(total, stake):
    return round(total * stake, 2), round(total * stake - stake, 2)


def fair_probs(odds: dict):
    """Tek bahisçinin tam seçenek seti -> (marj, marjsız olasılıklar)."""
    s = sum(1 / o for o in odds.values())
    return s - 1, {k: 1 / o / s for k, o in odds.items()}


def age_hours(updated_at: str, now=None):
    then = datetime.fromisoformat(updated_at.replace("Z", "+00:00"))
    return ((now or datetime.now(timezone.utc)) - then).total_seconds() / 3600


def latest(rows):
    """(maç, pazar, seçim, kaynak, köken) başına son oran ve önceye göre değişim."""
    groups = {}
    for r in sorted(rows, key=lambda r: r["id"]):
        key = tuple(r[k] for k in ("match_name", "market", "selection", "source", "origin"))
        groups.setdefault(key, []).append(r)
    return [{**g[-1], "change": round(float(g[-1]["odd"]) - float(g[-2]["odd"]), 2) if len(g) > 1 else 0.0}
            for g in groups.values()]


def market_fair(rows, market, selections):
    """Tam seti veren bahisçilerin marjsız olasılık ve marj ortalaması."""
    books = {}
    for r in rows:
        if r["market"] == market and r["origin"] == "api":
            books.setdefault(r["source"], {})[r["selection"]] = float(r["odd"])
    full = [fair_probs(b) for b in books.values() if set(b) == set(selections)]
    if not full:
        return None, None
    return (sum(m for m, _ in full) / len(full),
            {s: sum(f[s] for _, f in full) / len(full) for s in selections})


def model_prob(result, market, selection):
    """(olasılık, NO BET gerekçesi). Model yoksa (None, None)."""
    if not result or not result.get("ok"):
        return None, None
    for p in result["picks"]:
        if p["market"] == market:
            return p["probs"].get(selection), p["no_bet"]
    team = re.match(r"(Ev|Dep\.) golü (\d+)\.5", market)
    if team:
        lam, line = result["xg"][0 if team[1] == "Ev" else 1], int(team[2])
        under = sum(exp(-lam) * lam ** k / factorial(k) for k in range(line + 1))
        return (1 - under if selection == "Üst" else under), None
    return None, None


def evaluate(p, odd, fair, confidence, no_bet, updated_at, now=None):
    if p is None:
        return "YETERSİZ VERİ"
    if updated_at and age_hours(updated_at, now) > STALE_HOURS:
        return "Oran eski"
    if no_bet or confidence != "Orta":
        return "Model güvenilir değil"
    if fair is None:
        return "Marj hesaplanamadı"
    if p - fair > 0.15:
        return "Model-piyasa farkı çok büyük, güvenilmez"
    if ev(p, odd) > 0.05 and p - fair > 0.05:
        return "Value adayı" if MODEL_VALIDATED else "İnceleme adayı (value bet sayılmaz: model doğrulanmadı)"
    return "Value yok"


def combined(picks):
    return round(prod(float(p["odd"]) for p in picks), 2) if picks else 0.0


def correlations(picks):
    out = []
    for i, a in enumerate(picks):
        for b in picks[i + 1:]:
            if a["match"] != b["match"]:
                continue
            names = a["market"] + " " + b["market"]
            if "Karşılıklı gol" in names and "Gol " in names:
                why = "toplam gol ve karşılıklı gol aynı skora bağlı"
            elif ("Maç sonucu" in names or "Çifte" in names) and "gol" in names.lower():
                why = "maç sonucu ile gol sayısı ilişkili"
            elif names.lower().count("korner") == 2:
                why = "toplam ve takım korneri birbirini içeriyor"
            else:
                why = "aynı maçın olayları ilişkili olabilir"
            out.append(f"{a['match']}: {a['market']} + {b['market']}: {why}.")
    return out


def combined_probability(picks):
    """Yalnızca farklı maçlar ve tüm olasılıklar varsa (bağımsızlık varsayımı)."""
    if not picks or len({p["match"] for p in picks}) < len(picks) or any(p.get("p") is None for p in picks):
        return None
    return prod(p["p"] for p in picks)


def _clean(name):
    text = unicodedata.normalize("NFKD", name.lower()).encode("ascii", "ignore").decode()
    return [w for w in re.findall(r"[a-z]+", text) if w not in {"fc", "cf", "afc", "sc", "ac", "club", "calcio"}]


def similarity(a, b):
    x, y = _clean(a), _clean(b)
    if x and y and (set(x) <= set(y) or set(y) <= set(x)):
        return 0.95
    return SequenceMatcher(None, " ".join(x), " ".join(y)).ratio()


def match_fixture(event, fixtures):
    """Saat (±2 sa) ve takım adlarıyla eşleştirir; belirsizse None."""
    when = lambda t: datetime.fromisoformat(t.replace("Z", "+00:00"))
    scored = sorted(((similarity(event["home_team"], f["home"]) + similarity(event["away_team"], f["away"])) / 2, i)
                    for i, f in enumerate(fixtures)
                    if abs((when(f["utc_date"]) - when(event["commence_time"])).total_seconds()) <= 7200)[::-1]
    if not scored or scored[0][0] < 0.55 or (len(scored) > 1 and scored[0][0] - scored[1][0] < 0.15):
        return None
    return fixtures[scored[0][1]]


def parse_events(events, league, fixtures):
    rows = []
    for e in events:
        f = match_fixture(e, fixtures)
        name = f"{f['home']} - {f['away']}" if f else f"{e['home_team']} - {e['away_team']}"
        for book in e.get("bookmakers", []):
            for market in book["markets"]:
                for o in market["outcomes"]:
                    if market["key"] == "h2h":
                        label, sel = "Maç sonucu", {e["home_team"]: "1", e["away_team"]: "2"}.get(o["name"], "X")
                    elif market["key"] == "totals" and o.get("point", 0) % 1 == 0.5:
                        label, sel = f"Gol {o['point']}", "Üst" if o["name"] == "Over" else "Alt"
                    else:
                        continue
                    rows.append({"fixture_id": f["id"] if f else None, "league": league,
                        "kickoff": e["commence_time"], "match_name": name, "market": label, "selection": sel,
                        "odd": o["price"], "source": book["title"], "origin": "api",
                        "updated_at": market.get("last_update") or book["last_update"]})
    return rows
