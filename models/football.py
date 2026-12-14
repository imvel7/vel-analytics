"""Puan durumu, takım özeti ve H2H. Yalnızca verilen maçlardan hesaplanır."""


def finished(rows):
    return sorted((r for r in rows if r["status"] == "FINISHED" and r["ft_home"] is not None), key=lambda r: r["utc_date"])


def games(rows, team):
    """Takımın bitmiş maçları: (satır, atılan, yenilen, iç_saha_mı)."""
    out = []
    for r in finished(rows):
        if r["home"] == team:
            out.append((r, r["ft_home"], r["ft_away"], True))
        elif r["away"] == team:
            out.append((r, r["ft_away"], r["ft_home"], False))
    return out


def result(gf, ga):
    return "G" if gf > ga else "M" if gf < ga else "B"


def summary(part):
    n = len(part)
    if not n:
        return None
    marks = [result(gf, ga) for _, gf, ga, _ in part]
    pts = 3 * marks.count("G") + marks.count("B")
    return {"n": n, "G": marks.count("G"), "B": marks.count("B"), "M": marks.count("M"), "pts_pm": pts / n,
            "gf_pm": sum(g[1] for g in part) / n, "ga_pm": sum(g[2] for g in part) / n}


def standings(rows):
    """Eşitlikte averaj, sonra atılan gol; resmî ligler farklı kural kullanabilir."""
    teams = {}
    for r in finished(rows):
        for name, crest in ((r["home"], r.get("home_crest")), (r["away"], r.get("away_crest"))):
            teams.setdefault(name, {"team": name, "crest": crest})
            teams[name]["crest"] = crest or teams[name]["crest"]
    table = []
    for name, base in teams.items():
        g = games(rows, name)
        s = summary(g)
        table.append({**base, "O": s["n"], "G": s["G"], "B": s["B"], "M": s["M"], "A": sum(x[1] for x in g),
                      "Y": sum(x[2] for x in g), "P": 3 * s["G"] + s["B"], "form": [result(x[1], x[2]) for x in g[-5:]]})
    table.sort(key=lambda t: (-t["P"], -(t["A"] - t["Y"]), -t["A"], t["team"]))
    return [{**t, "rank": i + 1, "AV": t["A"] - t["Y"]} for i, t in enumerate(table)]


def h2h(rows, home, away, minimum=3):
    """İki takımın birbirine karşı bitmiş maçları. Veri azsa 'enough' False döner."""
    met = [r for r in finished(rows) if {r["home"], r["away"]} == {home, away}]
    n = len(met)
    if not n:
        return None
    wins = {home: 0, away: 0, "__draw__": 0}
    for r in met:
        wins["__draw__" if r["ft_home"] == r["ft_away"] else r["home"] if r["ft_home"] > r["ft_away"] else r["away"]] += 1
    total = [r["ft_home"] + r["ft_away"] for r in met]
    ht = [r for r in met if r["ht_home"] is not None]
    at_home = [r for r in met if r["home"] == home]
    return {"n": n, "enough": n >= minimum, "home_wins": wins[home], "draws": wins["__draw__"], "away_wins": wins[away],
            "goals_pm": sum(total) / n, "over25": sum(t > 2 for t in total) / n,
            "btts": sum(r["ft_home"] > 0 and r["ft_away"] > 0 for r in met) / n,
            "ht_leader_wins": None if not ht else sum((r["ht_home"] != r["ht_away"]) for r in ht) / len(ht),
            "home_record": f"{sum(r['ft_home'] > r['ft_away'] for r in at_home)}-{sum(r['ft_home'] == r['ft_away'] for r in at_home)}-{sum(r['ft_home'] < r['ft_away'] for r in at_home)}" if at_home else None,
            "last": [(r["utc_date"][:10], r["home"], r["ft_home"], r["ft_away"], r["away"]) for r in met[-5:]]}


def analytics(rows, team):
    """Gol temelli gelişmiş takım analizi; yalnızca verilen maçlardan."""
    g = games(rows, team)
    if not g:
        return None
    n = len(g)
    ht = [(gf, (r["ht_home"] if home else r["ht_away"])) for r, gf, ga, home in g if r["ht_home"] is not None]
    def streak(pred):
        k = 0
        for item in reversed(g):
            if not pred(item):
                break
            k += 1
        return k
    ga_home = [x[2] for x in g if x[3]]
    ga_away = [x[2] for x in g if not x[3]]
    return {"n": n, "from": g[0][0]["utc_date"][:10], "to": g[-1][0]["utc_date"][:10],
            "gf_pm": sum(x[1] for x in g) / n, "ga_pm": sum(x[2] for x in g) / n,
            "ht_gf": sum(h for _, h in ht) / len(ht) if ht else None,
            "h2_gf": sum(f - h for f, h in ht) / len(ht) if ht else None,
            "clean": sum(x[2] == 0 for x in g), "failed": sum(x[1] == 0 for x in g),
            "score_streak": streak(lambda x: x[1] > 0), "unbeaten": streak(lambda x: x[1] >= x[2]),
            "ga_home": sum(ga_home) / len(ga_home) if ga_home else None,
            "ga_away": sum(ga_away) / len(ga_away) if ga_away else None}
