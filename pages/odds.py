from datetime import datetime
import pandas as pd
import streamlit as st
from components import cards
from core import database as db, data_manager as dm
from core.config import MARKETS, TZ
from services import odds_api

cards.header("Oran Merkezi")
st.caption(f"Otomatik oran kaynağı: {odds_api.status()}. Yalnızca manuel giriş var.")
m, error = dm.load_matches(dm.today())
if error:
    st.error(error)
name = st.selectbox("Maç", m["name"])
if name is None:
    st.info("Veri mevcut değil.")
    st.stop()
market = st.selectbox("Bahis marketi", list(MARKETS))
selection = st.selectbox("Seçim", MARKETS[market])
odd = st.number_input("Oran", 1.01, 1000.0, 2.0, 0.01)
source = st.text_input("Oran kaynağı", "Manuel", max_chars=50)
prob = st.slider("Kendi olasılık tahmininiz (%)", 0, 100, 50)
cards.kpis({"Orandaki ima edilen olasılık": f"%{100 / odd:.1f}",
            "Fark (sizin − oran)": f"{prob - 100 / odd:+.1f} puan",
            "Beklenen değer": f"{prob / 100 * odd - 1:+.2f}"})
st.caption("Bahisçi marjı düşülmemiştir; sonuç sizin girdiğiniz olasılığa bağlıdır.")
row = {"match_name": name, "market": market, "selection": selection,
       "odd": odd, "source": source or "Manuel"}
if st.button("Oturum listesine ekle"):
    st.session_state.setdefault("odds", []).append(
        row | {"updated_at": datetime.now(TZ).isoformat(timespec="seconds")})
if db.admin_ok("odds_pin") and st.button("Veritabanına kaydet"):
    error = db.insert("odds", row)
    st.error(error) if error else st.success("Oran kaydedildi.")
saved, error = db.fetch("odds", 100)
if error:
    st.warning(error)
listing = st.session_state.get("odds", []) + saved
st.subheader("Oran listesi")
if listing:
    cols = ["match_name", "market", "selection", "odd", "source", "updated_at"]
    st.dataframe(pd.DataFrame(listing)[cols], hide_index=True)
else:
    st.info("Henüz oran yok.")
