import streamlit as st
from components import cards
from core import data_manager as dm
from core.config import LEAGUES

cards.header("Maçlar", demo=True)
m = dm.demo_matches()
league = st.selectbox("Lig", ["Tümü"] + LEAGUES)
date = st.date_input("Tarih", value=None, format="DD.MM.YYYY")
query = st.text_input("Takım ara").strip()
if league != "Tümü":
    m = m[m["league"] == league]
if date:
    m = m[m["date"] == date]
if query:
    m = m[m["name"].str.casefold().str.contains(query.casefold(), regex=False)]
if m.empty:
    st.info("Filtreye uyan maç yok. Filtreleri değiştirin.")
for _, match in m.sort_values(["date", "time"]).iterrows():
    cards.match_card(match)
    if st.button("Maç detayını aç", key=f"m{match['id']}"):
        st.session_state["match"] = match["name"]
        st.switch_page("pages/analysis.py")
