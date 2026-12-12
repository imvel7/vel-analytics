import streamlit as st
from components import cards
from core import data_manager as dm, labels
from models import goals
from services import football_api, odds_api, stats


@st.cache_data(ttl=300, show_spinner=False)
def analyze(league, home, away, utc):
    return goals.predict(dm.league_history(league)[0], home, away, goals.when({"utc_date": utc}))


cards.header("Ana Sayfa")
m, error = dm.load_matches(dm.today())
if error:
    st.error(error)
today = m[m["date"] == dm.today()]
live = m[m["state"].isin(["IN_PLAY", "PAUSED"])]
soon = m[m["state"].isin(["TIMED", "SCHEDULED"])]
cards.kpis({"Bugün": len(today), "Canlı": len(live), "Biten": int((today["state"] == "FINISHED").sum()), "Yaklaşan": len(soon)})
if len(live):
    cards.section("Canlı")
    for _, r in live.iterrows():
        cards.match_card(r, "Skor gecikmeli gelir")
picks, notes = [], {}
for _, r in soon.head(12).iterrows():
    res = analyze(r["league"], r["home"], r["away"], r["utc"])
    if res["ok"]:
        probs = res["picks"][0]["probs"]
        best = max(probs, key=probs.get)
        notes[r["id"]] = f"{labels.choice('Maç sonucu', best, r['home'], r['away'])} %{100 * probs[best]:.0f}"
        picks.append((probs[best], r))
cards.section("Öne çıkan analizler")
for p, r in sorted(picks, key=lambda x: -x[0])[:3]:
    cards.match_card(r, notes[r["id"]])
    if st.button("Analizi aç", key=f"top{r['id']}"):
        st.session_state["match"], st.session_state["match_row"] = r["name"], r.to_dict()
        st.switch_page("pages/analysis.py")
if not picks:
    st.caption("Tahmin için yeterli veri olan yaklaşan maç yok.")
cards.section("Bugün ve yaklaşan maçlar")
for _, r in soon.head(10).iterrows():
    cards.match_card(r, notes.get(r["id"], "Tahmin yok"))
if soon.empty:
    st.caption("Yaklaşan maç bulunamadı.")
cards.section("Veri durumu")
ok, when = cards.data_status()
st.dataframe({"Kaynak": ["Maç verisi", "Oranlar", "Korner/kart/şut"], "Durum": [football_api.status(), odds_api.status(), "CSV, 6 saatte bir"],
              "Son güncelleme": [when, "Oranlar sayfasında", "—"]}, hide_index=True)
st.caption("Tahminler henüz kanıtlanmadı; bahis önerisi değildir. 18+")
