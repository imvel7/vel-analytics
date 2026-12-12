import streamlit as st
from components import cards
from core import data_manager as dm
from models import football
from services import stats

LEAGUES = ["Premier League", "La Liga", "Bundesliga", "Serie A", "Ligue 1", "Süper Lig"]
cards.header("Lig Merkezi")
league = st.selectbox("Lig", LEAGUES, label_visibility="collapsed")
st.caption("Şampiyonlar Ligi, Avrupa ve Konferans Ligi tabloları yok: kaynakta aşama bilgisi saklanmıyor. "
           "Bu turnuvaların maçları Maçlar sayfasında. Avrupa ve Konferans Ligi'nde maç verisi de yok.")
rows, error = dm.league_history(league)
if error:
    st.error(error)
tab1, tab2, tab3 = st.tabs(["Puan durumu", "Fikstür", "Sonuçlar"])
with tab1:
    table = football.standings(rows)
    if not table:
        st.info("Veri mevcut değil.")
    else:
        cards.table(["#", "Takım", "O", "G", "B", "M", "Av", "P", "Form"],
                    [[t["rank"], (t["team"], t["crest"]), t["O"], t["G"], t["B"], t["M"], f"{t['AV']:+d}", f"<b>{t['P']}</b>".replace("<b>", "").replace("</b>", ""), t["form"]] for t in table])
        st.caption("O oynanan, Av averaj, P puan. Eşitlikte averaj, sonra atılan gol kullanılır; resmî kurallar farklı olabilir.")
with tab2:
    m, _ = dm.load_matches(dm.today(), dm.today() + dm.timedelta(days=14))
    m = m[(m["league"] == league) & m["state"].isin(["TIMED", "SCHEDULED", "STARTED", "IN_PLAY", "PAUSED"])]
    for _, r in m.head(20).iterrows():
        cards.match_card(r)
    if m.empty:
        st.info("Önümüzdeki 14 günde maç yok veya veri mevcut değil.")
with tab3:
    last = dm.to_frame(football.finished(rows)[-15:][::-1])
    for _, r in last.iterrows():
        cards.match_card(r)
    if last.empty:
        st.info("Veri mevcut değil.")
