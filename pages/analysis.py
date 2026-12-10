import pandas as pd
import streamlit as st
from components import cards
from core import database as db, data_manager as dm
from models import goals

cards.header("Analiz Merkezi")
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

st.subheader("Genel değerlendirme")
if result["ok"]:
    lh, la = result["xg"]
    cards.kpis({f"{row['home']} gol beklentisi": f"{lh:.2f}", f"{row['away']} gol beklentisi": f"{la:.2f}",
                "İlk yarı toplam beklenti": f"{sum(result['ht_xg']):.2f}" if result["ht_xg"] else "Yetersiz",
                "Güven seviyesi": result["confidence"]})
    first, last = result["range"]
    st.caption(f"Model: {goals.MODEL}. Veri: {first:%d.%m.%Y} - {last:%d.%m.%Y}, ligde {result['n']} maç, "
               f"takım başına en az {result['team_n']}. Kadro ve sakatlık verisi yok. Kesin sonuç değildir.")
else:
    st.warning("NO BET (YETERSİZ VERİ): " + " ".join(result["reasons"]))

st.subheader("Form karşılaştırması")
table = []
for team in (row["home"], row["away"]):
    all_ = [x for x in past if team in (x["home"], x["away"])]
    for label, part in [("Son 5", all_[-5:]), ("Son 10", all_[-10:]),
                        ("İç saha", [x for x in all_ if x["home"] == team]),
                        ("Deplasman", [x for x in all_ if x["away"] == team])]:
        if part:
            goals_ = [(x["ft_home"], x["ft_away"]) if x["home"] == team else (x["ft_away"], x["ft_home"]) for x in part]
            table.append({"Takım": team, "Dilim": label, "Maç": len(part),
                          "G-B-M": "-".join(str(sum(c(f, a) for f, a in goals_)) for c in
                                            (lambda f, a: f > a, lambda f, a: f == a, lambda f, a: f < a)),
                          "Atılan ort.": round(sum(f for f, _ in goals_) / len(part), 2),
                          "Yenilen ort.": round(sum(a for _, a in goals_) / len(part), 2)})
if table:
    st.dataframe(pd.DataFrame(table), hide_index=True)
else:
    st.write("Veri mevcut değil.")

if result["ok"]:
    st.subheader("Olasılık tablosu ve gerekçeler")
    for p in result["picks"]:
        label = "NO BET" if p["no_bet"] else f"{p['pick']} %{100 * p['p']:.1f}"
        with st.expander(f"{p['market']}: {label}"):
            st.write(", ".join(f"{k}: %{100 * v:.1f}" for k, v in p["probs"].items()))
            gap = "hesaplanamadı" if result["gap"] is None else f"{100 * result['gap']:.0f} puan"
            st.write(p["no_bet"] or "Eşik aşıldı.")
            st.caption(f"Gol beklentisi {lh:.2f} - {la:.2f}; form modeliyle 1X2 farkı: {gap}. "
                       f"Güven: {result['confidence']}.")
    st.subheader("Öne çıkan analizler")
    good = sorted((p for p in result["picks"] if not p["no_bet"]), key=lambda p: -p["p"])[:3]
    for p in good:
        st.write(f"{p['market']}: **{p['pick']}**, %{100 * p['p']:.1f}")
    if not good:
        st.write("NO BET: eşiği geçen analiz yok.")
    st.caption("Oran karşılaştırması yapılmadı; yüksek olasılık değerli bahis demek değildir.")
    if row["state"] in ("TIMED", "SCHEDULED") and good and db.admin_ok("analysis_pin"):
        if st.button("Tahminleri kaydet"):
            if kickoff <= dm.now():
                st.error("Maç başlamış, kayıt yapılamaz.")
            else:
                e = db.upsert_new("predictions", [{"fixture_id": int(row["id"]), "league": row["league"],
                    "model": goals.MODEL, "match_name": name, "match_time": row["utc"], "market": p["market"],
                    "selection": p["pick"], "probability": round(100 * p["p"], 2)}
                    for p in result["picks"] if not p["no_bet"]], "fixture_id,market,model")
                st.error(e) if e else st.success("Kaydedildi. Önceki kayıtlar değiştirilmez.")

st.subheader("NO BET uyarıları")
for label in ["Korner", "Kart", "Şut", "Oyuncu"]:
    st.write(f"{label} analizleri: NO BET (YETERSİZ VERİ, kaynak bu veriyi sağlamıyor).")
