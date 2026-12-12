import streamlit as st
from components import cards
from core import data_manager as dm
from core.config import LEAGUES

cards.header("Maçlar")
with st.expander("Filtreler", expanded=False):
    league = st.selectbox("Lig", ["Tümü"] + LEAGUES)
    date = st.date_input("Tarih (boşsa dün ve sonraki 7 gün)", value=None, format="DD.MM.YYYY")
    query = st.text_input("Takım ara").strip()
m, error = dm.load_matches(date, date)
if error:
    st.error(error)
if league != "Tümü":
    m = m[m["league"] == league]
if query:
    m = m[m["name"].str.casefold().str.contains(query.casefold(), regex=False)]
if league in ("UEFA Avrupa Ligi", "UEFA Konferans Ligi"):
    st.info("Veri mevcut değil: bu organizasyon için ücretsiz kaynak bağlı değil.")
elif m.empty:
    st.info("Veri mevcut değil. Filtreleri değiştirin.")
if len(m) > 40:
    st.caption(f"{len(m)} maçın ilk 40'ı gösteriliyor. Filtre kullanın.")
for _, match in m.head(40).iterrows():
    cards.match_card(match)
    if st.button("Maç detayını aç", key=f"m{match['id']}"):
        st.session_state["match"] = match["name"]
        st.session_state["match_row"] = match.to_dict()
        st.switch_page("pages/analysis.py")
