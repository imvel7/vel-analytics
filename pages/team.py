import streamlit as st
from components import cards
from core import data_manager as dm
from models import counts, football, team_stats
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

cards.section("Gelişmiş analiz")
adv = football.analytics(rows, team)
if adv:
    cards.rows([("Kapsam", f"{adv['n']} maç, {adv['from']} - {adv['to']}"),
                ("Maç başına gol / yenilen", f"{adv['gf_pm']:.2f} / {adv['ga_pm']:.2f}"),
                ("İlk yarı / ikinci yarı atılan gol", "Veri mevcut değil" if adv["ht_gf"] is None else f"{adv['ht_gf']:.2f} / {adv['h2_gf']:.2f}"),
                ("Gol yemeden biten / gol atamadığı maç", f"{adv['clean']} / {adv['failed']}"),
                ("Gol serisi / yenilmezlik serisi", f"{adv['score_streak']} / {adv['unbeaten']} maç"),
                ("Savunma: iç saha / deplasman (yenilen/maç)", "Veri yok" if adv["ga_home"] is None or adv["ga_away"] is None else f"{adv['ga_home']:.2f} / {adv['ga_away']:.2f}")])
    srows2, serr2 = stats.season(league)
    nm = counts.find_team(team, {r["home"] for r in srows2} | {r["away"] for r in srows2}) if not serr2 else None
    more = []
    for label, keys in [("Şut", ("HS", "AS")), ("İsabetli şut", ("HST", "AST")), ("Korner", ("HC", "AC")), ("Sarı kart", ("HY", "AY")), ("Kırmızı kart", ("HR", "AR"))]:
        pr = counts.profile(srows2, nm, *keys) if nm else None
        more.append((f"{label} (kendi / rakip, maç başına)", f"{pr['own']:.2f} / {pr['opp']:.2f} (son {pr['n']} maç)" if pr else "Veri mevcut değil"))
    cards.rows(more)
    st.caption("Kaynaklar: maç skorları football-data.org / football-data.co.uk, şut-korner-kart football-data.co.uk. "
               "Veri mevcut değil: büyük şans, xG/xGA, ilk yarı korner ve kart.")

cards.section("Gelişmiş istatistikler")
adv = team_stats.advanced(srows, name) if name and not serr else None
if not adv:
    st.caption("Veri mevcut değil (kaynakta yeterli maç yok).")
else:
    fm = lambda v, f="{:.2f}": "Veri mevcut değil" if v is None else f.format(v)
    st.caption(f"Kaynak: football-data.co.uk, {adv['n']} maç ({adv['from']} - {adv['to']}).")
    cards.rows([("Maç başına gol", fm(adv["gf_pm"])), ("İlk yarı gol ort.", fm(adv["ht_gf_pm"])), ("İkinci yarı gol ort.", fm(adv["h2_gf_pm"])),
                ("Maç başına şut", fm(adv["shots_pm"])), ("İsabetli şut", fm(adv["sot_pm"])), ("Büyük şans, xG, xGA", "Veri mevcut değil (kaynakta yok)")])
    cards.rows([("Yenilen gol / maç", fm(adv["ga_pm"])), ("Gol yemeden biten maç", adv["clean_sheets"]), ("Gol atamadığı maç", adv["failed_to_score"]),
                ("Rakibe verilen şut", fm(adv["shots_against_pm"])), ("Rakibe verilen isabetli şut", fm(adv["sot_against_pm"])),
                ("Yenilen gol: iç saha / deplasman", f"{fm(adv['home_ga_pm'])} / {fm(adv['away_ga_pm'])}")])
    cards.rows([("Kazanılan korner", fm(adv["corners_for"])), ("Rakibe verilen korner", fm(adv["corners_against"])),
                ("Toplam korner", fm(adv["corners_total"])), ("İlk yarı korner", "Veri mevcut değil")])
    cards.rows([("Sarı kart / maç", fm(adv["yellow_pm"])), ("Kırmızı kart (toplam)", fm(adv["red_total"], "{}")), ("İlk yarı kart", "Veri mevcut değil")])
    cards.rows([("Gol serisi (maç)", adv["scoring_streak"]), ("Yenilmezlik serisi (maç)", adv["unbeaten_streak"])])
