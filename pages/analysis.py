import pandas as pd
import streamlit as st
from components import cards, charts
from core import database as db, data_manager as dm, labels
from core import validation
from models import counts, football, goals
from services import stats
from services.history import rows as history_rows

cards.header("Maç Analizi")
m, error = dm.load_matches()
if error:
    st.error(error)
chosen = st.session_state.get("match_row")
if chosen and chosen["id"] not in m["id"].values:
    m = pd.concat([pd.DataFrame([chosen]), m], ignore_index=True)
if m.empty:
    st.info("Veri mevcut değil.")
    st.stop()
names = m["name"].tolist()
selected = st.session_state.get("match")
with st.expander("Maçı değiştir"):
    name = st.selectbox("Maç", names, index=names.index(selected) if selected in names else 0)
st.session_state["match"] = name
row = m[m["name"] == name].iloc[0]
cards.hero(row)
history, error = dm.league_history(row["league"])
if error:
    st.error(error)
kickoff = goals.when({"utc_date": row["utc"]})
past = goals.past(history, kickoff)
result = goals.predict(history, row["home"], row["away"], kickoff)

def marks(team):
    out = []
    for x in [x for x in past if team in (x["home"], x["away"])][-5:]:
        gf, ga = (x["ft_home"], x["ft_away"]) if x["home"] == team else (x["ft_away"], x["ft_home"])
        out.append("G" if gf > ga else "M" if gf < ga else "B")
    return out


def pace(team, last=10):
    part = [x for x in past if team in (x["home"], x["away"])][-last:]
    if not part:
        return None, None, None
    gf = [x["ft_home"] if x["home"] == team else x["ft_away"] for x in part]
    ga = [x["ft_away"] if x["home"] == team else x["ft_home"] for x in part]
    pts = sum(3 if f > a else 1 if f == a else 0 for f, a in zip(gf, ga))
    return pts / len(part), sum(gf) / len(part), sum(ga) / len(part)


home, away = row["home"], row["away"]
cards.section("Son 5 maç")
cards.form_pills(home, marks(home))
cards.form_pills(away, marks(away))
st.caption("G galibiyet, B beraberlik, M mağlubiyet. En sağdaki en yeni.")
cards.section("İstatistik karşılaştırması (son 10 maç)")
ph, pa = pace(home), pace(away)
cards.compare([("Puan / maç", ph[0], pa[0], True), ("Atılan gol", ph[1], pa[1], True), ("Yenilen gol", ph[2], pa[2], False)]
              + ([("Beklenen gol", result["xg"][0], result["xg"][1], True)] if result["ok"] else []))
cards.section("Son 10 maç: gol farkı")
for tab, team in zip(st.tabs([home, away]), (home, away)):
    with tab:
        charts.form_chart(past, team)

rows, error = stats.season(row["league"])
extra = counts.predict(rows, home, away, row["utc"].replace("Z", "+00:00")) if not error else {}
picks = {p["market"]: p for p in result["picks"]} if result["ok"] else {}
cards.section("Gol, korner, kart, şut")
tabs = st.tabs(["Gol", "Korner", "Kart", "Şut"])
with tabs[0]:
    if not picks:
        st.write("Veri mevcut değil.")
    for line in (0.5, 1.5, 2.5, 3.5):
        p = picks.get(f"Gol {line}")
        if p:
            cards.bar(f"{int(line) + 1} gol veya fazlası", p["probs"]["Üst"])
    if picks:
        cards.bar("İki takım da gol atar", picks["Karşılıklı gol"]["probs"]["Var"])
        st.caption(f"Beklenen gol: {home} {result['xg'][0]:.1f}, {away} {result['xg'][1]:.1f}")
for tab, label in zip(tabs[1:], ("Korner", "Kart", "İsabetli şut")):
    with tab:
        if not validation.STAT_MODELS_VALIDATED:
            cards.no_bet("DOĞRULANMADI: geriye dönük test tabanı geçmedi veya yapılmadı")
        data = extra.get(label)
        if not data:
            st.write(error or "Yeterli veri yok.")
            continue
        st.caption(f"Beklenen toplam {data['total']:.1f} ({home} {data['home']:.1f}, {away} {data['away']:.1f})")
        for line, p in data["lines"].items():
            cards.bar(f"{int(line) + 1} veya fazlası", p)

cards.section("Tahminler")
if not result["ok"]:
    st.warning("NO BET (YETERSİZ VERİ): " + " ".join(result["reasons"]))
else:
    for title, market in [("Kim kazanır?", "Maç sonucu"), ("İlk yarı", "İlk yarı sonucu")]:
        if market in picks:
            st.caption(title)
            for key, value in picks[market]["probs"].items():
                cards.bar(labels.choice(market, key, home, away), value)
            if picks[market]["no_bet"]:
                cards.no_bet("NO BET")
    with st.expander("Tüm pazarlar"):
        for p in result["picks"]:
            text = "NO BET" if p["no_bet"] else f"{labels.choice(p['market'], p['pick'], home, away)} (%{100 * p['p']:.0f})"
            cards.rows([(labels.market_name(p["market"]), text)])
    good = [p for p in result["picks"] if not p["no_bet"]]
    if row["id"] > 0 and row["state"] in ("TIMED", "SCHEDULED") and good and db.admin_ok("analysis_pin"):
        if st.button("Tahminleri kaydet"):
            if kickoff <= dm.now():
                st.error("Maç başlamış, kayıt yapılamaz.")
            else:
                e = db.upsert_new("predictions", [{"fixture_id": int(row["id"]), "league": row["league"],
                    "model": goals.MODEL, "match_name": name, "match_time": row["utc"], "market": p["market"],
                    "selection": p["pick"], "probability": round(100 * p["p"], 2)}
                    for p in result["picks"] if not p["no_bet"]], "fixture_id,market,model")
                st.error(e) if e else st.success("Kaydedildi. Önceki kayıtlar değiştirilmez.")

cards.section("Veri yeterliliği ve güven")
if result["ok"]:
    first, last = result["range"]
    cards.kpis({"Güven": result["confidence"], "Ligdeki maç": result["n"], "Takım başına": f"En az {result['team_n']}"})
    cards.rows([("Veri aralığı", f"{first:%d.%m.%Y} - {last:%d.%m.%Y}"), ("Model", goals.MODEL),
                ("Kadro ve sakatlık", "Veri mevcut değil"), ("Geçmiş testi", "Kısıtlı, kanıtlanmadı")])
else:
    st.write("Yetersiz veri nedeniyle güven hesaplanamadı.")
cards.section("Bu sonuç neden çıktı?")
if result["ok"]:
    lh, la = result["xg"]
    stronger = home if lh > la else away
    st.write(f"Ligdeki {result['n']} bitmiş maçın skorlarından iki takımın hücum ve savunma gücü hesaplandı; "
             f"yeni maçlar daha çok sayıldı ve iç saha avantajı eklendi. Sonuçta {home} için {lh:.1f}, {away} için {la:.1f} gol "
             f"bekleniyor, bu yüzden {stronger} hafif öne çıkıyor. Bu bir tahmindir; kesin sonuç değildir.")
else:
    st.write("Tahmin üretecek kadar veri yok.")
st.caption("Korner, kart ve şut tahminleri geriye dönük test edilmedi. Oyuncu verisi yok. İstatistik: football-data.co.uk.")

cards.section("Karşılıklı geçmiş (H2H)")
_srows = (history_rows(row["league"]) or stats.history(row["league"])) if row["league"] in stats.CODES else []
_names = {r["home"] for r in _srows} | {r["away"] for r in _srows}
_h, _a = counts.find_team(row["home"], _names), counts.find_team(row["away"], _names)
_res = football.h2h(_srows, _h, _a) if _h and _a else None
if not _res:
    st.caption("Kaynakta bu iki takımın karşılaşma verisi yok.")
else:
    if not _res["enough"]:
        st.warning(f"Yalnızca {_res['n']} maç var (son 4 sezon). Yetersiz veri, yorum yapılamaz.")
    cards.rows([("Maç sayısı", _res["n"]), (f"{row['home']} G / B / {row['away']} G", f"{_res['home_wins']} / {_res['draws']} / {_res['away_wins']}"),
                ("Maç başına gol", f"{_res['goals_pm']:.2f}"), ("2.5 üst oranı", f"%{100 * _res['over25']:.0f}"),
                ("Karşılıklı gol oranı", f"%{100 * _res['btts']:.0f}"),
                (f"{row['home']} iç sahada (G-B-M)", _res["home_record"] or "Veri yok"),
                ("İlk yarıda önde bitenler", f"%{100 * _res['ht_leader_wins']:.0f}" if _res["ht_leader_wins"] is not None else "Veri yok")])
    for d, h, hg, ag, a in _res["last"][::-1]:
        st.caption(f"{d}  {h} {hg}-{ag} {a}")
