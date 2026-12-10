import pandas as pd
import streamlit as st
from components import cards
from core import database as db, data_manager as dm
from core.config import MARKETS

cards.header("Kupon Oluşturucu")
m, error = dm.load_matches(dm.today())
if error:
    st.error(error)
picks = st.session_state.setdefault("coupon", [])
name = st.selectbox("Maç", m[m["state"].isin(["TIMED", "SCHEDULED"])]["name"])
market = st.selectbox("Market", list(MARKETS))
selection = st.selectbox("Seçim", MARKETS[market])
odd = st.number_input("Oran", 1.01, 1000.0, 1.50, 0.01)
if st.button("Kupona ekle", type="primary", disabled=name is None):
    new = {"match": name, "market": market, "selection": selection, "odd": odd}
    if any(p["match"] == name and p["market"] == market for p in picks):
        st.error("Bu maçın bu marketi zaten kuponda.")
    else:
        picks.append(new)
for i, p in enumerate(picks):
    st.write(f"**{p['match']}**: {p['market']} {p['selection']} @ {p['odd']:.2f}")
    if st.button("Seçimi sil", key=f"del{i}"):
        picks.pop(i)
        st.rerun()
if not picks:
    st.info("Kupon boş. Yukarıdan seçim ekleyin.")
else:
    total = dm.combined_odds(picks)
    cards.kpis({"Kombine oran": f"{total:.2f}", "Seçim sayısı": len(picks)})
    st.warning("Korelasyon kontrolü henüz yapılmıyor. Seçimler bağımsız olmayabilir.")
    if len({p["match"] for p in picks}) < len(picks):
        st.error("Aynı maçtan birden çok seçim var: çarpım oranı yanıltıcı olabilir.")
    if db.admin_ok("coupon_pin") and st.button("Kuponu kaydet"):
        error = db.insert("coupons", {"selections": picks, "total_odds": total})
        st.error(error) if error else st.success("Kupon kaydedildi.")
saved, error = db.fetch("coupons", 20)
st.subheader("Kayıtlı kuponlar (herkese görünür)")
if error:
    st.warning(error)
elif saved:
    st.dataframe(pd.DataFrame([{"Tarih": c["created_at"][:10], "Oran": c["total_odds"],
        "Seçimler": "; ".join(f"{'[DEMO] ' if s.get('demo') else ''}{s['match']} {s['market']} {s['selection']}"
                             for s in c["selections"])} for c in saved]), hide_index=True)
else:
    st.info("Kayıtlı kupon yok.")
