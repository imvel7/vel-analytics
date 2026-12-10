"""Zaman ağırlıklı hücum/savunma Poisson modeli + Dixon-Coles düzeltmesi."""
from datetime import datetime
from math import lgamma
import numpy as np

MODEL, HALF_LIFE, RIDGE, MIN_TEAM, MIN_LEAGUE, MAX_AGE = "poisson-dc-1", 90, 3.0, 6, 50, 45


def when(m):
    return datetime.fromisoformat(m["utc_date"].replace("Z", "+00:00"))


def past(matches, as_of):
    """Veri sızıntısı koruması: yalnızca as_of öncesi bitmiş maçlar."""
    return sorted((m for m in matches if m["status"] == "FINISHED" and m["ft_home"] is not None
                   and when(m) < as_of), key=when)


def fit(matches, as_of, key="ft", rho_fit=True):
    ms = [m for m in matches if m[key + "_home"] is not None]
    teams = sorted({m[s] for m in ms for s in ("home", "away")})
    ix = {t: i for i, t in enumerate(teams)}
    n = len(teams)
    h = np.array([ix[m["home"]] for m in ms])
    a = np.array([ix[m["away"]] for m in ms])
    x = np.array([m[key + "_home"] for m in ms], float)
    y = np.array([m[key + "_away"] for m in ms], float)
    w = 0.5 ** (np.array([(as_of - when(m)).days for m in ms]) / HALF_LIFE)
    att, dfn = np.zeros(n), np.zeros(n)
    mu, home = np.log(max((w @ y) / w.sum(), 0.1)), 0.2
    for _ in range(150):
        lh = np.exp(mu + home + att[h] - dfn[a])
        la = np.exp(mu + att[a] - dfn[h])
        rh, ra = w * (x - lh), w * (y - la)
        count = lambda i, v: np.bincount(i, v, n)
        att += 0.5 * (count(h, rh) + count(a, ra) - RIDGE * att) / (count(h, w * lh) + count(a, w * la) + RIDGE)
        dfn += 0.5 * (-count(a, rh) - count(h, ra) - RIDGE * dfn) / (count(a, w * lh) + count(h, w * la) + RIDGE)
        mu += 0.3 * (rh.sum() + ra.sum()) / (w @ (lh + la))
        home += 0.3 * rh.sum() / (w @ lh)
    rho = 0.0
    if rho_fit:
        def loglik(r):
            tau = np.ones(len(x))
            tau = np.where((x == 0) & (y == 0), 1 - lh * la * r, tau)
            tau = np.where((x == 0) & (y == 1), 1 + lh * r, tau)
            tau = np.where((x == 1) & (y == 0), 1 + la * r, tau)
            tau = np.where((x == 1) & (y == 1), 1 - r, tau)
            return w @ np.log(np.clip(tau, 1e-9, None))
        rho = float(max(np.linspace(-0.15, 0.15, 31), key=loglik))
    return {"ix": ix, "att": att, "dfn": dfn, "mu": mu, "home": home, "rho": rho}


def rates(p, home, away):
    h, a = p["ix"][home], p["ix"][away]
    return (float(np.exp(p["mu"] + p["home"] + p["att"][h] - p["dfn"][a])),
            float(np.exp(p["mu"] + p["att"][a] - p["dfn"][h])))


def matrix(lh, la, rho=0.0):
    k = np.arange(11)
    pmf = lambda l: np.exp(k * np.log(l) - l - np.array([lgamma(i + 1) for i in k]))
    m = np.outer(pmf(lh), pmf(la))
    m[0, 0] *= 1 - lh * la * rho
    m[0, 1] *= 1 + lh * rho
    m[1, 0] *= 1 + la * rho
    m[1, 1] *= 1 - rho
    m = np.clip(m, 0, None)
    return m / m.sum()


def result_probs(m):
    return {"1": float(np.tril(m, -1).sum()), "X": float(np.trace(m)), "2": float(np.triu(m, 1).sum())}


def markets(m, ht=None):
    r = result_probs(m)
    total = np.add.outer(np.arange(11), np.arange(11))
    out = {"Maç sonucu": r, "Çifte şans": {"1X": r["1"] + r["X"], "12": r["1"] + r["2"], "X2": r["X"] + r["2"]}}
    if ht is not None:
        out["İlk yarı sonucu"] = result_probs(ht)
    for line in (0.5, 1.5, 2.5, 3.5):
        over = float(m[total > line].sum())
        out[f"Gol {line}"] = {"Üst": over, "Alt": 1 - over}
    yes = float(m[1:, 1:].sum())
    out["Karşılıklı gol"] = {"Var": yes, "Yok": 1 - yes}
    return out


def form_rates(history, home, away):
    """Karşılaştırma modeli: son 10 iç saha / deplasman ortalaması."""
    hs = [m for m in history if m["home"] == home][-10:]
    aw = [m for m in history if m["away"] == away][-10:]
    if len(hs) < 3 or len(aw) < 3:
        return None
    mean = lambda ms, k: sum(m[k] for m in ms) / len(ms)
    return (max((mean(hs, "ft_home") + mean(aw, "ft_home")) / 2, 0.2),
            max((mean(aw, "ft_away") + mean(hs, "ft_away")) / 2, 0.2))


def predict(matches, home, away, as_of):
    history = past(matches, as_of)
    played = {t: [m for m in history if t in (m["home"], m["away"])] for t in (home, away)}
    count = min(len(v) for v in played.values())
    reasons = []
    if len(history) < MIN_LEAGUE:
        reasons.append(f"Ligde {len(history)} bitmiş maç var, en az {MIN_LEAGUE} gerekli.")
    if count < MIN_TEAM:
        reasons.append(f"Takım başına en az {MIN_TEAM} maç gerekli, mevcut: {count}.")
    if count and max((as_of - when(v[-1])).days for v in played.values()) > MAX_AGE:
        reasons.append(f"Son maç verisi {MAX_AGE} günden eski.")
    if reasons:
        return {"ok": False, "reasons": reasons}
    params = fit(history, as_of)
    lh, la = rates(params, home, away)
    ht_matches = [m for m in history if m["ht_home"] is not None]
    ht, ht_rates = None, None
    if len(ht_matches) >= MIN_LEAGUE:
        ht_rates = rates(fit(ht_matches, as_of, "ht", False), home, away)
        ht = matrix(*ht_rates)
    table = markets(matrix(lh, la, params["rho"]), ht)
    form = form_rates(history, home, away)
    gap = None
    if form:
        other = result_probs(matrix(*form))
        gap = max(abs(other[k] - table["Maç sonucu"][k]) for k in other)
    # Güven; olasılıktan bağımsızdır. Kadro verisi olmadığı için en fazla "Orta".
    confidence = "Orta" if count >= 10 and gap is not None and gap <= 0.10 else "Düşük"
    picks = []
    for name, probs in table.items():
        best = max(probs, key=probs.get)
        threshold = {3: 0.45, 2: 0.60}[len(probs)] if name != "Çifte şans" else 0.70
        why = None
        if probs[best] < threshold:
            why = f"En yüksek olasılık eşiğin (%{threshold * 100:.0f}) altında."
        elif name in ("Maç sonucu", "Çifte şans") and (gap is None or gap > 0.15):
            why = "Güç modeli ile form modeli çelişiyor veya form verisi yetersiz."
        picks.append({"market": name, "pick": best, "p": probs[best], "probs": probs, "no_bet": why})
    return {"ok": True, "picks": picks, "xg": (lh, la), "ht_xg": ht_rates, "gap": gap,
            "confidence": confidence, "n": len(history), "team_n": count,
            "range": (when(history[0]), when(history[-1]))}
