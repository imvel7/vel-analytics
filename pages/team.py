import streamlit as st
from components import cards
from core import data_manager as dm
from models import counts, football
from services import stats

cards.header("Takım Profili")
league = st.selectbox("Lig", ["Premier League", "La Liga", "Bundesliga", "Serie A", "Ligue 1", "Süper Lig"], label_visibility="collapsed")
rows, error = dm.league_history(league)
if error:
    st.error(error)
table = football.standings(rows)
if not table:
    st.info("Veri mevcut değil.")
    st.stop()
by_name = {t["team"]: t for t in table}
team = st.selectbox("Takım", sorted(by_name), label_visibility="collapsed")
t = by_name[team]
g = football.games(rows, team)
cards.kpis({"Sıra": t["rank"], "Puan": t["P"], "Oynanan": t["O"], "Av": f"{t['AV']:+d}"})
cards.section("Form")
cards.form_pills(team, t["form"])
cards.section("İç saha ve deplasman")
home, away = football.summary([x for x in g if x[3]]), football.summary([x for x in g if not x[3]])
cards.compare([(label, home[key] if home else 0, away[key] if away else 0, up)
               for label, key, up in [("Puan / maç", "pts_pm", True), ("Atılan gol", "gf_pm", True), ("Yenilen gol", "ga_pm", False)]])
st.caption("Sol: iç saha, sağ: deplasman.")
cards.section("Son maçlar")
l5, l10 = football.summary(g[-5:]), football.summary(g[-10:])
cards.rows([(f"Son {s['n']} maç (G-B-M)", f"{s['G']}-{s['B']}-{s['M']} | {s['pts_pm']:.2f} puan/maç | {s['gf_pm']:.1f}:{s['ga_pm']:.1f} gol")
            for s in (l5, l10) if s] or [("Veri", "Veri mevcut değil")])
cards.section("Korner, kart, şut")
srows, serr = stats.season(league)
name = counts.find_team(team, {r["home"] for r in srows} | {r["away"] for r in srows}) if not serr else None
items = []
for label, (hk, ak, _) in counts.STATS.items():
    p = counts.profile(srows, name, hk, ak) if name else None
    items.append((label, f"{p['own']:.1f} kendi, {p['opp']:.1f} rakip (son {p['n']} maç)" if p else "Veri mevcut değil"))
items.append(("xG / xGA", "Veri mevcut değil (kaynakta yok)"))
cards.rows(items)
cards.section("Gelecek maçlar")
m, _ = dm.load_matches(dm.today(), dm.today() + dm.timedelta(days=21))
m = m[(m["home"] == team) | (m["away"] == team)]
m = m[m["state"].isin(["TIMED", "SCHEDULED", "STARTED", "IN_PLAY", "PAUSED"])]
for _, r in m.head(5).iterrows():
    cards.match_card(r)
if m.empty:
    st.caption("Veri mevcut değil.")
cards.section("Geçmiş maçlar")
past = dm.to_frame([x[0] for x in g[-8:]][::-1])
for _, r in past.iterrows():
    cards.match_card(r)
