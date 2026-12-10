import pandas as pd
import streamlit as st
from components import cards
from core import data_manager as dm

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
st.write(f"İlk yarı: {row['half']}. Maç sonu: {row['score']}.")
st.caption("Kadro, ilk 11, olaylar, korner, kart, şut, xG ve oyuncu verisi: Veri mevcut değil.")
for team in (row["home"], row["away"]):
    st.subheader(f"{team}: son maçlar")
    form = dm.last_matches(team)
    if form:
        st.dataframe(pd.DataFrame(form), hide_index=True)
    else:
        st.write("Veri mevcut değil.")
categories = ["Maç sonucu", "Gol", "Korner", "Kart", "Şut", "Oyuncu"]
for tab, category in zip(st.tabs(categories), categories):
    with tab:
        st.warning(f"{category}: NO BET (Yetersiz Veri)")
        cards.kpis({"Olasılık": "—", "Tahmin": "—", "Güven seviyesi": "—",
                    "Veri yeterliliği": "Yetersiz"})
