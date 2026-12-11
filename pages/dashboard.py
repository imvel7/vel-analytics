import streamlit as st
from components import cards
from core import data_manager as dm, labels
from models import goals

cards.header("VEL ANALYTICS")
st.write("Bir maça dokunun, tahmin ve oranları görün.")
m, error = dm.load_matches(dm.today())
if error:
    st.error(error)
upcoming = m[m["state"].isin(["TIMED", "SCHEDULED", "IN_PLAY", "PAUSED"])]
league = st.selectbox("Lig", ["Tüm ligler"] + sorted(upcoming["league"].unique()))
if league != "Tüm ligler":
    upcoming = upcoming[upcoming["league"] == league]
if upcoming.empty:
    st.info("Yaklaşan maç bulunamadı.")
histories = {}
for _, match in upcoming.head(10).iterrows():
    if match["league"] not in histories:
        histories[match["league"]] = dm.league_history(match["league"])[0]
    result = goals.predict(histories[match["league"]], match["home"], match["away"], goals.when({"utc_date": match["utc"]}))
    note = "Tahmin için yeterli veri yok"
    if result["ok"]:
        probs = result["picks"][0]["probs"]
        best = max(probs, key=probs.get)
        note = f"En olası: {labels.choice('Maç sonucu', best, match['home'], match['away'])} (%{100 * probs[best]:.0f})"
    cards.match_card(match, note)
    if st.button("Analizi aç", key=f"d{match['id']}"):
        st.session_state["match"] = match["name"]
        st.session_state["match_row"] = match.to_dict()
        st.switch_page("pages/analysis.py")
st.caption("Tahminler henüz kanıtlanmadı; bahis önerisi değildir. 18+")
