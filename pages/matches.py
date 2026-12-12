import streamlit as st
from components import cards
from core import data_manager as dm
from core.config import LEAGUES

cards.header("Maçlar")
with st.expander("Filtreler", expanded=False):
    c1, c2 = st.columns(2)
    league = c1.selectbox("Lig", ["Tümü"] + LEAGUES)
    date = c2.date_input("Tarih", value=None, format="DD.MM.YYYY")
    query = st.text_input("Takım ara", placeholder="Örn. Arsenal").strip()
st.caption("Tarih seçilmezse dün ve sonraki 7 gün gösterilir.")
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
day = None
for _, match in m.head(40).iterrows():
    if match["date"] != day:
        day = match["date"]
        cards.section(f"{day:%d.%m.%Y}")
    cards.match_item(match, where="list")
