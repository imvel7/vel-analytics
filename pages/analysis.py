import pandas as pd
import streamlit as st
from components import cards
from core import database as db, data_manager as dm, labels
from models import counts, goals
from services import stats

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
name = st.selectbox("Maç", names, index=names.index(selected) if selected in names else 0)
st.session_state["match"] = name
row = m[m["name"] == name].iloc[0]
cards.match_card(row)
history, error = dm.league_history(row["league"])
if error:
    st.error(error)
kickoff = goals.when({"utc_date": row["utc"]})
past = goals.past(history, kickoff)
result = goals.predict(history, row["home"], row["away"], kickoff)

def form(team):
    marks = []
    for x in [x for x in past if team in (x["home"], x["away"])][-5:]:
        gf, ga = (x["ft_home"], x["ft_away"]) if x["home"] == team else (x["ft_away"], x["ft_home"])
        marks.append("🟢" if gf > ga else "🔴" if gf < ga else "🟡")
    return " ".join(marks) or "Veri yok"


st.subheader("Son 5 maç")
st.write(f"**{row['home']}**: {form(row['home'])}")
st.write(f"**{row['away']}**: {form(row['away'])}")
st.caption("🟢 galibiyet, 🟡 beraberlik, 🔴 mağlubiyet. En sağdaki en yeni.")

if not result["ok"]:
    st.warning("Bu maç için tahmin yapılamıyor. " + " ".join(result["reasons"]))
else:
    picks = {p["market"]: p for p in result["picks"]}
    for title, market in [("Kim kazanır?", "Maç sonucu"), ("3 veya daha fazla gol olur mu?", "Gol 2.5"),
                          ("İki takım da gol atar mı?", "Karşılıklı gol")]:
        st.subheader(title)
        for key, value in picks[market]["probs"].items():
            cards.bar(labels.choice(market, key, row["home"], row["away"]), value)
        if picks[market]["no_bet"]:
            st.caption("⚠️ Öneri yok: bu soruda sonuç belirsiz.")
    lh, la = result["xg"]
    st.write(f"Beklenen gol: **{row['home']} {lh:.1f}**, **{row['away']} {la:.1f}**")
    st.info(f"Güven: {result['confidence']}. Sakatlık ve kadro bilgisi yok. Model henüz kanıtlanmadı.")
    with st.expander("Diğer tahminler"):
        for p in result["picks"]:
            text = "Öneri yok" if p["no_bet"] else f"{labels.choice(p['market'], p['pick'], row['home'], row['away'])} (%{100 * p['p']:.0f})"
            st.write(f"{labels.market_name(p['market'])}: {text}")
    with st.expander("Nasıl hesaplandı?"):
        st.write(f"Ligdeki {result['n']} bitmiş maçın skorlarından takımların hücum ve savunma gücü hesaplanır. Yeni maçlar daha çok sayılır.")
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

rows, error = stats.season(row["league"])
extra = counts.predict(rows, row["home"], row["away"], row["utc"].replace("Z", "+00:00")) if not error else {}
for label, icon, color in [("Korner", "🚩", "#2F80ED"), ("Kart", "🟨", "#F2B705"), ("İsabetli şut", "🎯", "#12B886")]:
    st.subheader(f"{icon} {label}")
    data = extra.get(label)
    if not data:
        st.write(error or "Yeterli veri yok.")
        continue
    st.write(f"Beklenen toplam: **{data['total']:.1f}** ({row['home']} {data['home']:.1f}, {row['away']} {data['away']:.1f})")
    for line, p in data["lines"].items():
        cards.bar(f"{int(line) + 1} veya fazla", p, color)
st.caption("Korner, kart (sarı) ve şut tahminleri geriye dönük test edilmedi. Oyuncu verisi yok. İstatistik: football-data.co.uk.")
