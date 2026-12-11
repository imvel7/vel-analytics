import pandas as pd
import streamlit as st
from components import cards, picker
from core import betting, database as db
from core.config import MARKETS
from services import odds_api

cards.header("Oran Merkezi")
st.caption(f"Kaynak: The Odds API ({odds_api.status()}). İddaa/Misli oranları otomatik alınmaz; elle girilir.")
admin = db.admin_ok("odds_pin")
if admin:
    league = st.selectbox("Oran çekilecek lig (2 kredi)", list(odds_api.SPORTS))
    if st.button("Oranları güncelle"):
        message, error = odds_api.fetch(league)
        st.error(error) if error else st.success(message)
match, rows, result = picker.pick("o_", admin)
if match is None:
    st.stop()
if admin:
    with st.expander("Manuel oran ekle"):
        market = st.selectbox("Pazar", list(MARKETS))
        selection = st.selectbox("Seçim", MARKETS[market])
        odd = st.number_input("Oran", 1.01, 1000.0, 2.0, 0.01)
        source = st.text_input("Kaynak", "İddaa", max_chars=50)
        if st.button("Kaydet"):
            error = db.insert("odds", {"fixture_id": match["id"], "league": match["league"],
                "kickoff": match["utc"], "match_name": match["name"], "market": market,
                "selection": selection, "odd": odd, "source": source or "Manuel", "origin": "manual"})
            st.error(error) if error else st.success("Kaydedildi. Görmek için sayfayı yenileyin.")
if not rows:
    st.info("Bu maç için oran yok.")
    st.stop()
df = pd.DataFrame(rows)
df["odd"] = df["odd"].astype(float)
df["köken"] = df["origin"].map({"api": "API", "manual": "Manuel"})
market = st.selectbox("Bahis pazarı", sorted(df["market"].unique()))
part = df[df["market"] == market]
st.subheader("Karşılaştırma")
st.dataframe(part.groupby("selection")["odd"].agg(["max", "min", "mean", "count"]).round(2)
             .rename(columns={"max": "En yüksek", "min": "En düşük", "mean": "Ortalama", "count": "Kaynak"}))
margin, fair = betting.market_fair(rows, market, MARKETS.get(market, []))
st.caption(f"Ortalama bahisçi marjı: %{100 * margin:.1f}" if margin is not None else "Marj: Veri mevcut değil.")
st.dataframe(part.assign(değişim=part["change"].map(lambda c: f"▲ {c}" if c > 0 else f"▼ {-c}" if c < 0 else "-"))
             [["selection", "odd", "değişim", "source", "köken", "updated_at"]]
             .sort_values(["selection", "odd"], ascending=[True, False]), hide_index=True)
st.subheader("Value analizi (en yüksek oran)")
for selection, group in part.groupby("selection"):
    best = group.loc[group["odd"].idxmax()]
    p, no_bet = betting.model_prob(result, market, selection)
    confidence = result.get("confidence") if result else None
    fp = fair.get(selection) if fair else None
    verdict = betting.evaluate(p, best["odd"], fp, confidence, no_bet, best["updated_at"])
    with st.expander(f"{selection} @ {best['odd']:.2f}: {verdict}"):
        st.write(f"İma edilen: %{100 * betting.implied(best['odd']):.1f}. Marjsız piyasa: "
                 + (f"%{100 * fp:.1f}." if fp is not None else "Veri mevcut değil."))
        if p is not None:
            st.write(f"Model: %{100 * p:.1f}. EV: {betting.ev(p, best['odd']):+.3f}. Value: %{100 * betting.ev(p, best['odd']):+.1f}.")
        st.caption(f"Veri: {'yeterli' if p is not None else 'yetersiz'}. Güven: {confidence or 'Veri mevcut değil'}. "
                   f"Kaynak: {best['source']} ({best['köken']}). Pozitif EV kazanç garantisi değildir.")
