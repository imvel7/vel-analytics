import pandas as pd
import streamlit as st
from components import cards, charts
from core import database as db, data_manager as dm
from services import football_api, odds_api, telegram_service

cards.header("VEL ANALYTICS")
m, api_error = dm.load_matches()
if api_error:
    st.error(api_error)
day = m[m["date"] == dm.today()]
rows, error = db.fetch("predictions")
rate, n = dm.success_rate(rows)
cards.kpis({"Günün maçı": len(day), "Analiz edilen maç": 0,
            "Başarı oranı": f"%{rate:.1f} ({n} sonuç)" if n else "Veri bekleniyor"})
live = m["state"].isin(["IN_PLAY", "PAUSED"])
for title, part in [("Bugünün maçları", day), ("Canlı maçlar", m[live]),
                    ("Yaklaşan karşılaşmalar", m[(m["date"] > dm.today()) & m["state"].isin(["TIMED", "SCHEDULED"])]),
                    ("Sonuçlanan maçlar", m[m["state"] == "FINISHED"].iloc[::-1])]:
    with st.expander(f"{title} ({len(part)})", expanded=title == "Bugünün maçları"):
        if part.empty:
            st.write("Veri mevcut değil.")
        for _, match in part.head(15).iterrows():
            cards.match_card(match)
st.subheader("Günün analizleri")
st.info("Analiz motoru 3. aşamada eklenecek.")
st.subheader("Son tahminler")
if error:
    st.warning(error)
elif rows:
    st.dataframe(pd.DataFrame(rows[:5])[["match_name", "market", "selection", "status"]],
                 hide_index=True)
else:
    st.info("Henüz tahmin yok.")
done = [r for r in rows if r["status"] != "pending"]
charts.bar(["Başarılı", "Başarısız"] if done else [],
           [sum(r["status"] == s for r in done) for s in ("won", "lost")], "Sonuçlanan tahminler")
st.subheader("Bağlantılar ve veri kaynakları")
st.table(pd.DataFrame({"Kaynak": ["Supabase", "Futbol API", "Oran API", "Telegram"],
    "Durum": ["Sorun var" if error else "Bağlı", football_api.status(),
              odds_api.status(), telegram_service.status()]}).set_index("Kaynak"))
