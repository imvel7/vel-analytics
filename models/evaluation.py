from math import log
from models import goals


def outcome(market, pick, m):
    """Tahmin tuttu mu? Gerekli skor yoksa None."""
    key = "ht" if market == "İlk yarı sonucu" else "ft"
    h, a = m[key + "_home"], m[key + "_away"]
    if m["status"] != "FINISHED" or h is None or a is None:
        return None
    sign = "1" if h > a else "2" if h < a else "X"
    if market in ("Maç sonucu", "İlk yarı sonucu"):
        return pick == sign
    if market == "Çifte şans":
        return sign in pick
    if market == "Karşılıklı gol":
        return (h > 0 and a > 0) == (pick == "Var")
    if market.startswith("Gol "):
        return (h + a > float(market[4:])) == (pick == "Üst")
    return None


def binary_metrics(pairs):
    """pairs: [(olasılık, tuttu_mu)]"""
    n = len(pairs)
    clip = lambda p: min(max(p, 1e-6), 1 - 1e-6)
    return {"Adet": n, "İsabet %": round(100 * sum(y for _, y in pairs) / n, 1),
            "Ort. olasılık %": round(100 * sum(p for p, _ in pairs) / n, 1),
            "Brier": round(sum((p - y) ** 2 for p, y in pairs) / n, 3),
            "Log loss": round(-sum(log(clip(p) if y else 1 - clip(p)) for p, y in pairs) / n, 3)}


def backtest(matches, limit=150):
    """Zaman sıralı 1X2 testi. Her maç yalnızca kendi gününden önceki veriyle tahmin edilir."""
    finished = [m for m in matches if m["status"] == "FINISHED" and m["ft_home"] is not None]
    finished.sort(key=goals.when)
    cache, rows = {}, []
    for m in finished[-limit:]:
        day = goals.when(m).replace(hour=0, minute=0, second=0)
        if day not in cache:
            history = goals.past(finished, day)
            cache[day] = (history, goals.fit(history, day) if len(history) >= goals.MIN_LEAGUE else None)
        history, params = cache[day]
        if not params or any(sum(t in (x["home"], x["away"]) for x in history) < goals.MIN_TEAM
                             for t in (m["home"], m["away"])):
            continue
        model = goals.result_probs(goals.matrix(*goals.rates(params, m["home"], m["away"]), params["rho"]))
        signs = ["1" if x["ft_home"] > x["ft_away"] else "2" if x["ft_home"] < x["ft_away"] else "X" for x in history]
        base = {k: signs.count(k) / len(signs) for k in "1X2"}
        actual = next(k for k in "1X2" if outcome("Maç sonucu", k, m))
        rows.append((model, base, actual))
    if not rows:
        return None
    report = {"Adet": len(rows)}
    for i, name in enumerate(("Model", "Taban")):
        report[name] = {
            "Brier": round(sum(sum((r[i][k] - (k == r[2])) ** 2 for k in "1X2") for r in rows) / len(rows), 3),
            "Log loss": round(-sum(log(max(r[i][r[2]], 1e-6)) for r in rows) / len(rows), 3),
            "İsabet %": round(100 * sum(max(r[i], key=r[i].get) == r[2] for r in rows) / len(rows), 1)}
    bins = {}
    for model, _, actual in rows:
        for k, p in model.items():
            bins.setdefault(min(int(p * 5), 4), []).append((p, k == actual))
    report["Kalibrasyon"] = [{"Aralık": f"%{b * 20}-{b * 20 + 20}", **binary_metrics(v)} for b, v in sorted(bins.items())]
    return report


def backtest_counts(rows, label, limit=120):
    """Korner/kart/şut modeli: zaman sıralı, her maç yalnızca öncesindeki veriyle. Taban: lig alt/üst oranı."""
    from models import counts
    hk, ak, _ = counts.STATS[label]
    done = sorted((r for r in rows if r["status"] == "FINISHED" and r.get(hk) is not None), key=lambda r: r["utc_date"])
    out = {"model": [], "taban": []}
    for r in done[-limit:]:
        data = counts.predict(rows, r["home"], r["away"], r["utc_date"]).get(label)
        before = [x for x in done if x["utc_date"] < r["utc_date"]]
        if not data or len(before) < 40:
            continue
        total = r[hk] + r[ak]
        for line, p in data["lines"].items():
            base = sum(x[hk] + x[ak] > line for x in before) / len(before)
            y = total > line
            out["model"].append((p - y) ** 2)
            out["taban"].append((base - y) ** 2)
    n = len(out["model"])
    return None if n < 30 else {"Adet": n, "Model Brier": round(sum(out["model"]) / n, 3), "Taban Brier": round(sum(out["taban"]) / n, 3)}
