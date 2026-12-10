from datetime import datetime
import pandas as pd
import streamlit as st
from components import cards
from core import database as db, data_manager as dm
from core.config import TZ

cards.header("Tahmin Geçmişi")
rows, error = db.fetch("predictions")
if error:
    st.warning(error)
rate, n = dm.success_rate(rows)
cards.kpis({"Toplam kayıt (en çok 500)": len(rows), "Sonuçlanan": n,
            "Başarı oranı": f"%{rate:.1f}" if n else "Veri bekleniyor"})
if rows:
    df = pd.DataFrame(rows)
    df["status"] = df["status"].map({"pending": "Bekliyor", "won": "Başarılı", "lost": "Başarısız"})
    st.dataframe(df.drop(columns="id"), hide_index=True)
else:
    st.info("Henüz kayıt yok.")

if db.admin_ok("history_pin"):
    st.subheader("Yeni tahmin")
    with st.form("new", clear_on_submit=True):
        name = st.text_input("Gerçek maç (Ev - Deplasman)", max_chars=100)
        date = st.date_input("Maç tarihi", dm.today())
        clock = st.time_input("Maç saati (İstanbul)")
        market = st.text_input("Market", max_chars=50)
        selection = st.text_input("Tahmin", max_chars=50)
        prob = st.number_input("Tahmin edilen olasılık (%)", 0.0, 100.0, 50.0)
        if st.form_submit_button("Tahmini kaydet"):
            when = datetime.combine(date, clock, TZ)
            if not (name.strip() and market.strip() and selection.strip()):
                st.error("Maç, market ve tahmin alanlarını doldurun.")
            elif when <= datetime.now(TZ):
                st.error("Başlamış maça tahmin eklenemez.")
            else:
                e = db.insert("predictions", {"match_name": name.strip(), "match_time": when.isoformat(),
                    "market": market.strip(), "selection": selection.strip(), "probability": prob})
                st.error(e) if e else st.success("Tahmin kaydedildi. Listeyi görmek için sayfayı yenileyin.")
    started = {f"#{r['id']} {r['match_name']} ({r['market']})": r["id"] for r in rows
               if r["status"] == "pending"
               and datetime.fromisoformat(r["match_time"]) < datetime.now(TZ)}
    if started:
        st.subheader("Sonuç gir")
        pick = st.selectbox("Tahmin", list(started))
        result = st.text_input("Gerçekleşen sonuç (maç bittiyse)", max_chars=50)
        outcome = st.radio("Durum", ["Başarılı", "Başarısız"], index=None)
        if st.button("Sonucu kaydet"):
            if not result.strip() or not outcome:
                st.error("Sonucu ve durumu girin.")
            else:
                e = db.update("predictions", started[pick], {"actual_result": result.strip(),
                    "status": "won" if outcome == "Başarılı" else "lost"})
                st.error(e) if e else st.success("Sonuç kaydedildi.")
