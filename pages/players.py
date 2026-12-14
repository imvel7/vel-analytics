import streamlit as st
from core import database as db
from components import cards, charts
from models import players as pm
from services import players

cards.header("Oyuncular")
st.caption("Herkese açık kaynak: football-data.org gol krallığı. Fantasy Premier League API yalnızca yöneticinin kişisel kullanımı içindir.")
tab1, tab2 = st.tabs(["Premier League (yönetici)", "Gol krallığı (herkese açık)"])
def fpl_tab():
        people, teams, error = players.fpl()
        if error:
            st.error(error)
            return
        team = st.selectbox("Takım", sorted(set(teams.values())))
        query = st.text_input("Oyuncu ara").strip().casefold()
        pool = [p for p in people if p["team"] == team and query in p["name"].casefold()]
        pool.sort(key=lambda p: -(p["minutes"] or 0))
        if not pool:
            st.info("Oyuncu bulunamadı.")
            return
        p = st.selectbox("Oyuncu", pool, format_func=lambda p: f"{p['name']} ({p['pos']}, {p['minutes'] or 0} dk)")
        cards.section("Temel bilgiler")
        cards.rows([("Takım", p["team"]), ("Mevki", p["pos"]), ("Forma numarası", p["number"] or "Veri mevcut değil"),
                    ("Yaş, boy, uyruk, fotoğraf", "Veri mevcut değil (kaynakta yok)")])
        cards.section("Sezon")
        cards.kpis({"Dakika": p["minutes"] or 0, "İlk 11": p["starts"] if p["starts"] is not None else "—",
                    "Gol": p["goals"] or 0, "Asist": p["assists"] or 0})
        ga90 = pm.per90((p["goals"] or 0) + (p["assists"] or 0), p["minutes"])
        items = [("Sarı kart", p["yellow"]), ("Kırmızı kart", p["red"]), ("xG", None if p["xg"] is None else f"{p['xg']:.2f}"),
                 ("xA", None if p["xa"] is None else f"{p['xa']:.2f}"),
                 ("Gol+asist / 90 dk", "180 dakikadan az, hesaplanmadı" if ga90 is None else f"{ga90:.2f}")]
        if p["pos"] in ("Kaleci", "Defans"):
            items += [("Gol yemeden biten maç", p["cs"])]
        if p["pos"] == "Kaleci":
            items += [("Kurtarış", p["saves"])]
        cards.rows([(k, "Veri mevcut değil" if v is None else v) for k, v in items])
        st.caption("Maç sayısı yerine dakika temelli ölçü kullanılır. Kaynakta olmayanlar: " + ", ".join(pm.UNAVAILABLE) + ".")
        cards.section("Son maçlar")
        hist, herr = players.fpl_history(p["id"])
        if herr:
            st.caption(herr)
        played = [h for h in hist if h["minutes"]][-8:][::-1]
        if played:
            cards.table(["Hf", "Rakip", "Dk", "G", "A", "xG", "xA"],
                        [[h["gw"], f"{h['opp']} ({'E' if h['home'] else 'D'})", h["minutes"], h["goals"], h["assists"],
                          "—" if h["xg"] is None else f"{h['xg']:.2f}", "—" if h["xa"] is None else f"{h['xa']:.2f}"] for h in played])
            cards.section("Sezon içi değişim")
            charts.player_chart(hist)
        elif not herr:
            st.caption("Veri mevcut değil.")


with tab1:
    if db.admin_ok():
        fpl_tab()
    else:
        st.info("Premier League oyuncu verisi (Fantasy Premier League API) yalnızca kişisel kullanıma açıktır; Premier League şartları "
                "başkalarına gösterilmesine izin vermiyor. Bu bölüm bu yüzden yalnızca yönetici girişiyle görünür. Herkese açık oyuncu verisi için yandaki sekmeye bakın.")
with tab2:
    st.info("Süper Lig ve UEFA turnuvaları için doğrulanmış ücretsiz oyuncu kaynağı yok. "
            "football-data.org gol krallığı listesi ücretsiz planda erişilebilir olmayabilir; aşağıda deneyebilirsiniz.")
    league = st.selectbox("Lig", ["Premier League", "La Liga", "Bundesliga", "Serie A", "Ligue 1", "UEFA Şampiyonlar Ligi"])
    if st.button("Gol krallığını getir"):
        rows, err = players.scorers(league)
        if err:
            st.warning(err)
        elif not rows:
            st.info("Veri mevcut değil.")
        else:
            cards.table(["#", "Oyuncu", "O", "G", "A", "P"], [[r["rank"], (f"{r['name']} ({r['team']})", r["crest"]), r["played"], r["goals"],
                         r["assists"] if r["assists"] is not None else "—", r["pens"] if r["pens"] is not None else "—"] for r in rows])
            st.caption("O oynanan maç, P penaltı golü. Yalnızca ilk 50 gol atan oyuncu; tüm oyuncu verisi değildir.")
