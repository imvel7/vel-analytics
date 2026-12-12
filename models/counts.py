"""Korner, kart ve şut: takım ortalamaları + negatif binom dağılımı."""
from math import exp, lgamma, log
from core.betting import similarity

STATS = {"Korner": ("HC", "AC", [8.5, 9.5, 10.5]), "Kart": ("HY", "AY", [3.5, 4.5, 5.5]),
         "İsabetli şut": ("HST", "AST", [7.5, 8.5, 9.5])}
ALIAS = {"Nottingham": "Nott'm Forest", "Wolverhampton": "Wolves", "Atleti": "Ath Madrid", "Athletic": "Ath Bilbao",
         "Barça": "Barcelona", "PSG": "Paris SG", "M'gladbach": "M'gladbach", "Bayern": "Bayern Munich"}


def find_team(team, names):
    if team in names:
        return team
    if ALIAS.get(team) in names:
        return ALIAS[team]
    best = max(names, key=lambda n: similarity(team, n), default=None)
    return best if best and similarity(team, best) >= 0.6 else None


def over_prob(mean, var, line):
    """P(toplam > line). Varyans ortalamadan büyükse negatif binom, değilse Poisson."""
    under = 0.0
    for k in range(int(line) + 1):
        if var > mean * 1.01:
            r = mean * mean / (var - mean)
            under += exp(lgamma(k + r) - lgamma(r) - lgamma(k + 1) + r * log(r / (r + mean)) + k * log(mean / (r + mean)))
        else:
            under += exp(k * log(mean) - mean - lgamma(k + 1))
    return 1 - under


def predict(rows, home, away, as_of):
    done = [r for r in rows if r["status"] == "FINISHED" and r["utc_date"] < as_of]
    names = {r["home"] for r in done} | {r["away"] for r in done}
    h, a = find_team(home, names), find_team(away, names)
    out = {}
    for label, (hk, ak, lines) in STATS.items():
        ms = [r for r in done if r.get(hk) is not None and r.get(ak) is not None]
        mine = [r for r in ms if h in (r["home"], r["away"])]
        theirs = [r for r in ms if a in (r["home"], r["away"])]
        if len(ms) < 40 or min(len(mine), len(theirs)) < 6:
            continue
        league = sum(r[hk] + r[ak] for r in ms) / len(ms) / 2
        def avg(part, team, made):
            values = [r[hk] if (r["home"] == team) == made else r[ak] for r in part]
            return (sum(values) + 5 * league) / (len(values) + 5)  # lig ortalamasına doğru küçültme
        eh = (avg(mine, h, True) + avg(theirs, a, False)) / 2
        ea = (avg(theirs, a, True) + avg(mine, h, False)) / 2
        totals = [r[hk] + r[ak] for r in ms]
        mean = sum(totals) / len(totals)
        var = sum((t - mean) ** 2 for t in totals) / (len(totals) - 1)
        total = eh + ea
        out[label] = {"home": eh, "away": ea, "total": total, "n": min(len(mine), len(theirs)),
                      "lines": {line: over_prob(total, total * max(var / mean, 1), line) for line in lines}}
    return out


def profile(rows, team, hk, ak, last=10):
    """Takımın son maçlarında toplam, kendi ve rakibe verilen ortalama."""
    part = [r for r in rows if r["status"] == "FINISHED" and r.get(hk) is not None and team in (r["home"], r["away"])][-last:]
    if len(part) < 5:
        return None
    own = [r[hk] if r["home"] == team else r[ak] for r in part]
    opp = [r[ak] if r["home"] == team else r[hk] for r in part]
    return {"n": len(part), "total": (sum(own) + sum(opp)) / len(part), "own": sum(own) / len(part), "opp": sum(opp) / len(part)}


def best_line(lines: dict, minimum=0.58):
    """Çizgilerden en yüksek olasılıklı alt/üst seçimi; eşik altındaysa None."""
    line, p = max(lines.items(), key=lambda kv: max(kv[1], 1 - kv[1]))
    chance = max(p, 1 - p)
    return None if chance < minimum else (line, "ÜST" if p >= 0.5 else "ALT", chance)
