import streamlit as st
from components import cards
from core import data_manager as dm, database as db
from models import counts, football
from models import players as pm
from services import players, stats

cards.header("Karşılaştırma")
def fpl_compare():
        people, teams, error = players.fpl()
        if error:
            st.error(error)
            return
        st.caption("Yalnızca Premier League oyuncuları karşılaştırılır: aynı sezon ve aynı kaynak (FPL API).")
        label = lambda p: f"{p['name']} ({p['team']})"
        pool = sorted([p for p in people if (p["minutes"] or 0) > 0], key=lambda p: -(p["minutes"] or 0))
        c1, c2 = st.columns(2)
        a = c1.selectbox("Oyuncu 1", pool, format_func=label, index=0)
        b = c2.selectbox("Oyuncu 2", pool, format_func=label, index=1)
        v = lambda p, k: None if p[k] is None else float(p[k])
        ga90 = lambda p: pm.per90((p["goals"] or 0) + (p["assists"] or 0), p["minutes"])
        cards.compare([("Dakika", v(a, "minutes"), v(b, "minutes"), True), ("Gol", v(a, "goals"), v(b, "goals"), True),
                       ("Asist", v(a, "assists"), v(b, "assists"), True), ("xG", v(a, "xg"), v(b, "xg"), True),
                       ("xA", v(a, "xa"), v(b, "xa"), True), ("Gol+asist / 90", ga90(a), ga90(b), True),
                       ("Sarı kart", v(a, "yellow"), v(b, "yellow"), False), ("Kırmızı kart", v(a, "red"), v(b, "red"), False)])
        st.caption("Şut, isabetli şut ve pas isabeti kaynakta yok, bu yüzden karşılaştırmada yer almaz.")


kind = st.radio("Tür", ["Takım", "Oyuncu"], horizontal=True, label_visibility="collapsed")
if kind == "Takım":
    league = st.selectbox("Lig (iki takım aynı ligden ve aynı sezondan)", ["Premier League", "La Liga", "Bundesliga", "Serie A", "Ligue 1", "Süper Lig"])
    rows, error = dm.league_history(league)
    table = football.standings(rows)
    if len(table) < 2:
        st.info("Veri mevcut değil.")
        st.stop()
    names = sorted(t["team"] for t in table)
    c1, c2 = st.columns(2)
    a, b = c1.selectbox("Takım 1", names, index=0), c2.selectbox("Takım 2", names, index=1)
    if a == b:
        st.warning("İki farklı takım seçin.")
        st.stop()
    by = {t["team"]: t for t in table}
    ga, gb = football.games(rows, a), football.games(rows, b)
    sa, sb = football.summary(ga), football.summary(gb)
    ha, ab = football.summary([x for x in ga if x[3]]), football.summary([x for x in gb if not x[3]])
    f5a, f5b = football.summary(ga[-5:]), football.summary(gb[-5:])
    cards.section(f"{a} (sol) - {b} (sağ)")
    cards.compare([("Puan", by[a]["P"], by[b]["P"], True), ("Maç başına puan", sa["pts_pm"], sb["pts_pm"], True),
                   ("Atılan gol / maç", sa["gf_pm"], sb["gf_pm"], True), ("Yenilen gol / maç", sa["ga_pm"], sb["ga_pm"], False),
                   ("Son 5 maç puan/maç", f5a["pts_pm"] if f5a else None, f5b["pts_pm"] if f5b else None, True),
                   (f"{a} iç saha - {b} deplasman puan/maç", ha["pts_pm"] if ha else None, ab["pts_pm"] if ab else None, True)])
    srows, serr = stats.season(league)
    names_s = {r["home"] for r in srows} | {r["away"] for r in srows}
    pa, pb = counts.find_team(a, names_s), counts.find_team(b, names_s)
    extra = []
    for label, (hk, ak), up in [("Korner (kazanılan)", ("HC", "AC"), True), ("Sarı kart", ("HY", "AY"), False),
                                ("Şut", ("HS", "AS"), True), ("İsabetli şut", ("HST", "AST"), True)]:
        x, y = (counts.profile(srows, pa, hk, ak) if pa else None), (counts.profile(srows, pb, hk, ak) if pb else None)
        extra.append((label, x["own"] if x else None, y["own"] if y else None, up))
    cards.compare(extra)
    st.caption(f"Aynı ligden ve sezondan ({league}). Kaynak: football-data.org / football-data.co.uk. Verisi olmayan satırlar gösterilmez.")
else:
    st.caption("Herkese açık karşılaştırma: football-data.org gol krallığı. Aynı lig, aynı sezon, aynı kaynak.")
    league = st.selectbox("Lig", ["Premier League", "La Liga", "Bundesliga", "Serie A", "Ligue 1", "UEFA Şampiyonlar Ligi"])
    scorers, err = players.scorers(league)
    if err or len(scorers) < 2:
        st.info(err or "Veri mevcut değil.")
    else:
        c1, c2 = st.columns(2)
        label = lambda p: f"{p['name']} ({p['team']})"
        a = c1.selectbox("Oyuncu 1", scorers, format_func=label, index=0)
        b = c2.selectbox("Oyuncu 2", scorers, format_func=label, index=1)
        v = lambda p, k: None if p.get(k) is None else float(p[k])
        gm = lambda p: None if not p.get("played") else ((p.get("goals") or 0) + (p.get("assists") or 0)) / p["played"]
        cards.compare([("Oynanan maç", v(a, "played"), v(b, "played"), True), ("Gol", v(a, "goals"), v(b, "goals"), True),
                       ("Asist", v(a, "assists"), v(b, "assists"), True), ("Penaltı golü", v(a, "pens"), v(b, "pens"), True),
                       ("Gol+asist / maç", gm(a), gm(b), True)])
        st.caption("Dakika, şut, pas, xG, xA ve kart bu kaynakta yok, bu yüzden karşılaştırmada yer almaz. Liste yalnızca gol atan ilk oyuncuları içerir.")
    if db.admin_ok():
        st.divider()
        st.caption("Yönetici (kişisel kullanım): Premier League, Fantasy Premier League verisiyle.")
        fpl_compare()
