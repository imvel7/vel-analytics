import streamlit as st
from components import cards, charts
from core import data_manager as dm, validation
from models import counts, evaluation
from services import history, stats

cards.header("Model Performansı")
st.caption("Her maç yalnızca kendinden önceki verilerle tahmin edilir (veri sızıntısı yok). Taban: o ana kadarki lig ortalaması.")
cards.rows([("Korner, kart, şut modelleri", "Doğrulandı" if validation.STAT_MODELS_VALIDATED else "DOĞRULANMADI"),
            ("Gol modeli", "Sınırlı: Premier League testinde tabana çok yakındı")])
league = st.selectbox("Lig", list(stats.CODES))
store = st.session_state.setdefault("perf", {})
if st.button("Bu ligde testleri çalıştır", type="primary"):
    with st.spinner("Test çalışıyor, birkaç saniye sürebilir..."):
        hist, _ = dm.league_history(league)
        deep = history.rows(league)  # çok sezonlu geçmiş varsa onu kullan
        rows = deep or stats.season(league)[0]
        hist = [r for r in rows if r['status'] == 'FINISHED'] if deep else hist
        lim = 400 if deep else 120
        res = {"Gol (1X2)": evaluation.backtest(hist, limit=lim), "Toplam gol": evaluation.backtest_goals(hist, limit=lim)}
        for label in counts.STATS:
            res[label] = evaluation.backtest_counts(rows, label, limit=lim)
        store[league] = res
res = store.get(league)
if not res:
    st.info("Henüz test çalıştırılmadı.")
    st.stop()
cards.section("Sonuçlar")
table, labels, mb, bb = [], [], [], []
r = res["Gol (1X2)"]
if r:
    table.append(["Gol (1X2)", r["Adet"], "—", "—", r["Model"]["Brier"], r["Taban"]["Brier"], evaluation.verdict(r["Model"]["Brier"], r["Taban"]["Brier"], r["Adet"])])
    labels.append("1X2"); mb.append(r["Model"]["Brier"]); bb.append(r["Taban"]["Brier"])
for name in ["Toplam gol", *counts.STATS]:
    r = res.get(name)
    if not r:
        table.append([name, "<30", "—", "—", "—", "—", "Yetersiz örnek"])
        continue
    brier = r.get("Model Brier")
    table.append([name, r["Adet"], r["model"]["MAE"], r["model"]["RMSE"], brier if brier is not None else "—",
                  r.get("Taban Brier", "—"), evaluation.verdict(brier, r["Taban Brier"], r["Adet"]) if brier is not None
                  else ("Tabandan iyi" if r["model"]["MAE"] < r["taban"]["MAE"] else "Tabanı geçmiyor")])
    if brier is not None:
        labels.append(name); mb.append(brier); bb.append(r["Taban Brier"])
st.dataframe([dict(zip(["Model", "Test edilen", "MAE", "RMSE", "Brier", "Taban Brier", "Karar"], row)) for row in table], hide_index=True)
if labels:
    charts.compare_bars(labels, mb, bb, "Brier: düşük iyidir (Model, Taban)")
cards.section("Tahmin ve gerçekleşen")
pick = st.selectbox("Model", [k for k in ("Toplam gol", *counts.STATS) if res.get(k)] or ["-"])
if res.get(pick):
    cards.table(["Maç", "Tahmin", "Gerçek"], [[(n, None), p, a] for n, p, a in res[pick]["ornekler"]])
    st.caption(f"Ortalama mutlak hata (MAE) model {res[pick]['model']['MAE']}, taban {res[pick]['taban']['MAE']}.")
st.caption("100'den az maçla başarı iddiası yapılmaz. Model tabanı belirgin biçimde geçmeden tahminler güvenilir sayılmaz.")
