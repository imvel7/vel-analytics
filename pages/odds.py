import pandas as pd
import streamlit as st
from components import cards, picker
from core import betting, database as db, labels
from core.config import MARKETS
from services import odds_api

cards.header("Oranlar")
st.caption("Bir maç seçin; en yüksek oranı ve hangi sitede olduğunu görün.")
admin = db.admin_ok()
if admin:
    with st.expander("Yönetici: oranları güncelle"):
        league = st.selectbox("Lig (2 kredi)", list(odds_api.SPORTS))
        if st.button("Oranları güncelle"):
            message, error = odds_api.fetch(league)
            st.error(error) if error else st.success(message)
        st.caption(odds_api.status())
match, rows, result = picker.pick("o_", admin)
if match is None:
    st.stop()
home, away = match["name"].split(" - ", 1)
if admin:
    with st.expander("Yönetici: elle oran ekle"):
        market = st.selectbox("Bahis türü", list(MARKETS), format_func=labels.market_name)
        selection = st.selectbox("Seçenek", MARKETS[market], format_func=lambda s: labels.choice(market, s, home, away))
        odd = st.number_input("Oran", 1.01, 1000.0, 2.0, 0.01)
        source = st.text_input("Site", "İddaa", max_chars=50)
        if st.button("Kaydet"):
            error = db.insert("odds", {"fixture_id": match["id"], "league": match["league"],
                "kickoff": match["utc"], "match_name": match["name"], "market": market,
                "selection": selection, "odd": odd, "source": source or "Manuel", "origin": "manual"})
            st.error(error) if error else st.success("Kaydedildi.")
if not rows:
    st.info("Bu maç için henüz oran yok.")
    st.stop()
available = sorted({r["market"] for r in rows}, key=lambda x: (x != "Maç sonucu", x != "Gol 2.5", x))
market = st.selectbox("Bahis türü", available, format_func=labels.market_name)
part = [r for r in rows if r["market"] == market]
fair = betting.market_fair(rows, market, MARKETS.get(market, []))[1]
for selection in MARKETS.get(market, sorted({r["selection"] for r in part})):
    group = [r for r in part if r["selection"] == selection]
    if not group:
        continue
    best = max(group, key=lambda r: float(r["odd"]))
    p, _ = betting.model_prob(result, market, selection)
    st.subheader(labels.choice(market, selection, home, away))
    cards.kpis({f"En yüksek: {best['source']}": f"{float(best['odd']):.2f}",
                "Piyasaya göre ihtimal": f"%{100 * fair[selection]:.0f}" if fair else "—",
                "Bizim modele göre": f"%{100 * p:.0f}" if p is not None else "—"})
st.caption("İki ihtimal farklıysa bu fırsat olduğunu göstermez; model henüz kanıtlanmadı.")
with st.expander("Tüm sitelerin oranları"):
    st.dataframe(pd.DataFrame([{"Seçenek": labels.choice(market, r["selection"], home, away), "Oran": float(r["odd"]),
        "Site": r["source"], "Değişim": r["change"], "Güncelleme": r["updated_at"][:16].replace("T", " ") + " UTC"}
        for r in part]).sort_values(["Seçenek", "Oran"], ascending=[True, False]), hide_index=True)
