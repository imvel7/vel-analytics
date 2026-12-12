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
if not db.admin_ok():
    st.info("Tahmin kayıtlarının listesi yalnızca yöneticiye açıktır.")
elif rows:
    df = pd.DataFrame(rows)
    df["status"] = df["status"].map({"pending": "Bekliyor", "won": "Başarılı", "lost": "Başarısız"})
    st.dataframe(df.drop(columns="id"), hide_index=True)
else:
    st.info("Henüz kayıt yok.")

if db.admin_ok("history_pin"):
    cards.section("Yeni tahmin")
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
        cards.section("Sonuç gir")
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


from models import counts, evaluation
from services import football_api, stats

cards.section("Model performansı")
by_id = {}
ids = [r["fixture_id"] for r in rows if r.get("fixture_id")]
if ids:
    found, _ = db.select("fixtures", lambda q: q.in_("id", ids))
    by_id = {f["id"]: f for f in found}
groups, updated = {}, 0
for r in rows:
    f = by_id.get(r.get("fixture_id"))
    won = evaluation.outcome(r["market"], r["selection"], f) if f else None
    if won is None:
        continue
    if r["status"] == "pending" and db.admin_ok():
        updated += not db.update("predictions", r["id"], {"status": "won" if won else "lost",
            "actual_result": f"{f['ft_home']}-{f['ft_away']}"})
    for key in ("Tümü", "Pazar: " + r["market"], "Lig: " + r["league"]):
        groups.setdefault(key, []).append((float(r["probability"]) / 100, won))
if updated:
    st.success(f"{updated} tahmin gerçek skorla sonuçlandırıldı. Tabloyu görmek için yenileyin.")
if groups:
    st.dataframe(pd.DataFrame([{"Grup": k, **evaluation.binary_metrics(v)} for k, v in groups.items()]), hide_index=True)
    if len(groups["Tümü"]) < 100:
        st.warning("100'den az sonuç var; bu oranlar güvenilir performans sayılmaz.")
else:
    st.write("Veri mevcut değil.")
league = st.selectbox("Geriye dönük test (1X2)", list(football_api.CODES.values()))
if st.button("Testi çalıştır"):
    data, e = dm.league_history(league)
    report = None if e else evaluation.backtest(data)
    if not report:
        st.warning(e or "Test için yeterli veri yok.")
    else:
        st.write(f"{report['Adet']} maç. Taban: ligin geçmiş 1/X/2 oranları. Brier ve log loss düşükse iyidir.")
        st.dataframe(pd.DataFrame({k: report[k] for k in ("Model", "Taban")}).T)
        st.dataframe(pd.DataFrame(report["Kalibrasyon"]), hide_index=True)

cards.section("Korner, kart, şut modeli testi")
_l = st.selectbox("Lig", list(stats.CODES), key="cb_league")
_s = st.selectbox("İstatistik", list(counts.STATS), key="cb_stat")
if st.button("Testi çalıştır", key="cb_run"):
    _rows, _err = stats.season(_l)
    _res = None if _err else evaluation.backtest_counts(_rows, _s)
    if not _res:
        st.warning(_err or "Test için yeterli veri yok (en az 30 karşılaştırma gerekir).")
    else:
        st.dataframe([_res], hide_index=True)
        st.caption("Brier düşükse iyidir. Model tabanı belirgin biçimde geçmiyorsa güvenmeyin.")
