import streamlit as st
from components import cards
from core import data_manager as dm

cards.header("Analiz Merkezi", demo=True)
m = dm.demo_matches()
names = m["name"].tolist()
selected = st.session_state.get("match")
name = st.selectbox("Maç", names, index=names.index(selected) if selected in names else 0)
st.session_state["match"] = name
cards.match_card(m[m["name"] == name].iloc[0])
categories = ["Maç sonucu", "Gol", "Korner", "Kart", "Şut", "Oyuncu"]
for tab, category in zip(st.tabs(categories), categories):
    with tab:
        st.warning(f"{category}: NO BET (Yetersiz Veri)")
        cards.kpis({"Olasılık": "—", "Tahmin": "—", "Güven seviyesi": "—",
                    "Veri yeterliliği": "Yetersiz"})
