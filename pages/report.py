import streamlit as st
from components import cards
from core import data_manager as dm
from models import counts, goals
from services import stats

cards.header("Günün Raporu")
st.caption("Gerçek maç istatistiklerinden otomatik hesaplanır. Dil modeli değildir, sayı uydurmaz. Tahminler henüz kanıtlanmadı.")
days = st.radio("Kapsam", ["Bugün", "Bugün ve yarın"], horizontal=True, label_visibility="collapsed")
m, error = dm.load_matches(dm.today(), dm.today() + (dm.timedelta(days=1) if days != "Bugün" else dm.timedelta(0)))
if error:
    st.error(error)
m = m[m["state"].isin(["TIMED", "SCHEDULED"]) & m["league"].isin(list(stats.CODES))]
if m.empty:
    st.info("Bu aralıkta rapor için uygun maç yok. Raporda beş büyük lig ve Süper Lig yer alır.")
    st.stop()
items, cache = [], {}
for _, r in m.head(14).iterrows():
    if r["league"] not in cache:
        cache[r["league"]] = (dm.league_history(r["league"])[0], stats.season(r["league"])[0])
    history, rows = cache[r["league"]]
    kick = goals.when({"utc_date": r["utc"]})
    data = counts.predict(rows, r["home"], r["away"], r["utc"].replace("Z", "+00:00"))
    result = goals.predict(history, r["home"], r["away"], kick)
    picks = []
    for label, key in [("Korner", ("HC", "AC")), ("Kart", ("HY", "AY")), ("İsabetli şut", ("HST", "AST"))]:
        if label not in data:
            continue
        pick = counts.best_line(data[label]["lines"])
        if not pick:
            continue
        line, side, p = pick
        names = [counts.find_team(t, {x["home"] for x in rows} | {x["away"] for x in rows}) for t in (r["home"], r["away"])]
        why = []
        for team, name in zip((r["home"], r["away"]), names):
            pr = counts.profile(rows, name, *key) if name else None
            if pr:
                why.append(f"{team}: maçlarında ort. {pr['total']:.1f} {label.lower()} (kendi {pr['own']:.1f}, rakibe {pr['opp']:.1f}, son {pr['n']} maç)")
        picks.append({"title": f"{label} {line} {side}", "p": p, "why": why + [f"Beklenen toplam {data[label]['total']:.1f}"]})
    if result["ok"]:
        for p in result["picks"]:
            if p["market"] in ("Gol 2.5", "Karşılıklı gol") and not p["no_bet"] and p["p"] >= 0.58:
                name = {"Gol 2.5": "Gol 2.5 " + p["pick"].upper(), "Karşılıklı gol": "Karşılıklı gol " + p["pick"].upper()}[p["market"]]
                picks.append({"title": name, "p": p["p"], "why": [f"Beklenen gol {r['home']} {result['xg'][0]:.1f}, {r['away']} {result['xg'][1]:.1f}",
                                                               f"Güven: {result['confidence']}"]})
    items.append((r, sorted(picks, key=lambda x: -x["p"])))
from core import validation
ok_kind = lambda t: validation.STAT_MODELS_VALIDATED or t.startswith(("Gol", "Karşılıklı"))
flat = sorted(((p["p"], r["name"], p["title"]) for r, ps in items for p in ps if ok_kind(p["title"])), reverse=True)[:30]
seen, flat2 = set(), []
for x in flat:
    if x[1] not in seen:
        seen.add(x[1]); flat2.append(x)
flat = flat2
cards.section("En güçlü 3 seçim")
if flat:
    cards.rows([(name, f"{title}  %{100 * p:.0f}") for p, name, title in flat[:3]])
else:
    st.info("Doğrulanmış modellerden eşiği (%58) geçen seçim yok. Korner, kart ve şut seçimleri doğrulanana kadar bu özete alınmaz.")
cards.section("Maç maç")
for r, picks in items:
    with st.expander(f"{r['time']}  {r['name']}"):
        if not picks:
            cards.no_bet("NO BET")
            st.caption("Yeterli veri veya net bir eğilim yok.")
        for p in picks[:4]:
            cards.bar(p["title"] + ("" if ok_kind(p["title"]) else " (doğrulanmadı)"), p["p"])
            cards.rows([("Gerekçe", w) for w in p["why"][:3]])
st.caption("Şampiyonlar Ligi ve Avrupa kupaları için korner/kart verisi yok, bu yüzden raporda yer almaz. Oyuncu verisi yok. Bahis önerisi değildir. 18+")
