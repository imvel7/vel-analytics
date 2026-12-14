"""Gelişmiş takım istatistikleri; tek kaynaktan (CSV satırları) hesaplanır."""


def _avg(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def advanced(rows, team):
    g = sorted((r for r in rows if r["status"] == "FINISHED" and r["ft_home"] is not None and team in (r["home"], r["away"])),
               key=lambda r: r["utc_date"])
    if len(g) < 5:
        return None
    side = lambda r, h, a: r[h] if r["home"] == team else r[a]
    opp = lambda r, h, a: r[a] if r["home"] == team else r[h]
    gf = [side(r, "ft_home", "ft_away") for r in g]
    ga = [opp(r, "ft_home", "ft_away") for r in g]
    ht = [r for r in g if r["ht_home"] is not None]
    pair = lambda k1, k2: ([side(r, k1, k2) for r in g if r.get(k1) is not None], [opp(r, k1, k2) for r in g if r.get(k1) is not None])
    shots, shots_a = pair("HS", "AS")
    sot, sot_a = pair("HST", "AST")
    cor, cor_a = pair("HC", "AC")
    yel, _ = pair("HY", "AY")
    red, _ = pair("HR", "AR")
    run = lambda ok: next((i for i, x in enumerate(reversed(ok)) if not x), len(ok))
    home = [(side(r, "ft_home", "ft_away"), opp(r, "ft_home", "ft_away")) for r in g if r["home"] == team]
    away = [(side(r, "ft_home", "ft_away"), opp(r, "ft_home", "ft_away")) for r in g if r["away"] == team]
    return {"n": len(g), "from": g[0]["utc_date"][:10], "to": g[-1]["utc_date"][:10],
            "gf_pm": sum(gf) / len(g), "ga_pm": sum(ga) / len(g),
            "ht_gf_pm": _avg([side(r, "ht_home", "ht_away") for r in ht]),
            "h2_gf_pm": _avg([side(r, "ft_home", "ft_away") - side(r, "ht_home", "ht_away") for r in ht]),
            "clean_sheets": sum(a == 0 for a in ga), "failed_to_score": sum(f == 0 for f in gf),
            "home_ga_pm": _avg([a for _, a in home]), "away_ga_pm": _avg([a for _, a in away]),
            "shots_pm": _avg(shots), "sot_pm": _avg(sot), "shots_against_pm": _avg(shots_a), "sot_against_pm": _avg(sot_a),
            "corners_for": _avg(cor), "corners_against": _avg(cor_a), "corners_total": _avg([a + b for a, b in zip(cor, cor_a)]),
            "yellow_pm": _avg(yel), "red_total": sum(red) if red else None,
            "scoring_streak": run([f > 0 for f in gf]), "unbeaten_streak": run([f >= a for f, a in zip(gf, ga)])}
