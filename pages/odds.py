
import streamlit as st
from components import cards, picker
from core import betting, database as db, labels
from core.config import MARKETS
from services import odds_api

cards.header("Oranlar")
st.caption("Bir maç seçin; oranları ve ihtimalleri görün.")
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
    odds = [float(r["odd"]) for r in group]
    mean = sum(odds) / len(odds)
    move = sum(float(r["change"]) for r in group) / len(group)
    p, _ = betting.model_prob(result, market, selection)
    cards.section(labels.choice(market, selection, home, away))
    cards.kpis({"Ortalama oran": f"{mean:.2f}", "En yüksek oran": f"{max(odds):.2f}",
                "Hareket": ("▲ " if move > 0 else "▼ " if move < 0 else "") + (f"{abs(move):.2f}" if move else "Yok"),
                "Güncelleme": max(r["updated_at"] for r in group)[11:16] + " UTC"})
    if fair:
        cards.bar("Piyasaya göre ihtimal", fair[selection], "#2F80ED")
    if p is not None:
        cards.bar("Bizim modele göre", p, "#c33cff")
st.caption("İki ihtimalin farklı olması fırsat demek değildir; model henüz kanıtlanmadı. Oran yükseldikçe ihtimal düşer.")
if admin:
    with st.expander("Yönetici: kaynaklara göre oranlar"):
        st.dataframe([{"Seçenek": labels.choice(market, r["selection"], home, away), "Oran": float(r["odd"]),
                       "Kaynak": r["source"], "Değişim": r["change"]} for r in part], hide_index=True)
