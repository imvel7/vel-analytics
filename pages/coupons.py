import pandas as pd
import streamlit as st
from components import cards, picker
from core import betting, database as db, labels
from core.config import MARKETS
from core import data_manager as dm
from models import coupon, goals

cards.header("Kuponum")
st.caption("1) Maçı seçin. 2) Tahmininizi seçin. 3) Kupona ekleyin.")
admin = db.admin_ok("coupon_pin")
picks = st.session_state.setdefault("coupon", [])
cards.section("✨ Sitenin kupon önerisi")
upcoming, _ = dm.load_matches(dm.today())
upcoming = upcoming[upcoming["state"].isin(["TIMED", "SCHEDULED"])].head(30)
histories, items = {}, []
for _, m in upcoming.iterrows():
    if m["league"] not in histories:
        histories[m["league"]] = dm.league_history(m["league"])[0]
    items.append((m, goals.predict(histories[m["league"]], m["home"], m["away"], goals.when({"utc_date": m["utc"]}))))
idea = coupon.suggest(items)
for p in idea:
    home, away = p["match"].split(" - ", 1)
    cards.bar(f"{p['match']}: {labels.choice(p['market'], p['selection'], home, away)}", p["p"])
if idea:
    chance = betting.combined_probability(idea)
    st.warning(f"Hepsinin birden tutma ihtimali yaklaşık %{100 * chance:.0f}. Yani tutmama ihtimali %{100 - 100 * chance:.0f}.")
    st.caption("En olası seçimlerdir; kârlı olduğu anlamına gelmez. Model henüz kanıtlanmadı. 18+")
else:
    st.info("Şu an güvenle önerilecek en az iki seçim yok.")
cards.section("Kendi kuponunuz")
match, rows, result = picker.pick("c_", admin)
if match:
    market = st.selectbox("Bahis türü", list(MARKETS), format_func=labels.market_name)
    selection = st.selectbox("Tahmininiz", MARKETS[market], format_func=lambda s: labels.choice(market, s, match["home"] or "Ev sahibi", match["away"] or "Deplasman"))
    found = [r for r in rows if r["market"] == market and r["selection"] == selection]
    best = max(found, key=lambda r: float(r["odd"])) if found else None
    odd = st.number_input("Oran", 1.01, 1000.0, float(best["odd"]) if best else 1.50, 0.01,
                          key=f"{match['name']}{market}{selection}")
    from_source = best is not None and float(best["odd"]) == odd
    st.caption("Piyasa oranı" if from_source else "Elle girilen oran")
    if st.button("Kupona ekle", type="primary"):
        if any(p["match"] == match["name"] and p["market"] == market for p in picks):
            st.error("Bu maçın bu pazarı zaten kuponda.")
        else:
            p, no_bet = betting.model_prob(result, market, selection)
            fair = betting.market_fair(rows, market, MARKETS[market])[1]
            verdict = betting.evaluate(p, odd, fair.get(selection) if fair else None,
                result.get("confidence") if result else None, no_bet, best["updated_at"] if from_source else None)
            picks.append({"match": match["name"], "market": market, "selection": selection, "odd": odd,
                          "source": "Piyasa" if from_source else "Manuel", "p": p, "verdict": verdict,
                          "uid": st.session_state.setdefault("uid", 0)})
            st.session_state["uid"] += 1
for i, p in enumerate(picks):
    st.write(f"**{p['match']}**: {labels.choice(p['market'], p['selection'], *p['match'].split(' - ', 1))}")
    new = st.number_input("Oran", 1.01, 1000.0, float(p["odd"]), 0.01, key=f"edit{p.get('uid', i)}")
    if new != p["odd"]:
        p.update(odd=new, source="Manuel", verdict="Oran değiştirildi, yeniden değerlendirin")
    chance = "Veri mevcut değil" if p.get("p") is None else f"%{100 * p['p']:.1f}"
    st.caption(f"Kaynak: {p.get('source')}. Model: {chance}. {p.get('verdict', '')}")
    if st.button("Sil", key=f"del{p.get('uid', i)}"):
        picks.pop(i)
        st.rerun()
if picks:
    total = betting.combined(picks)
    stake = st.number_input("Bahis tutarı (TL)", 0.0, 1e6, 100.0, 10.0)
    win, profit = betting.payout(total, stake)
    cards.kpis({"Toplam oran": f"{total:.2f}", "Seçim": len(picks),
                "Potansiyel kazanç": f"{win:.2f} TL", "Net kâr": f"{profit:.2f} TL"})
    for warning in betting.correlations(picks):
        st.warning(warning)
    chance = betting.combined_probability(picks)
    if chance is not None:
        st.write(f"Bağımsızlık varsayımıyla tahmini olasılık: %{100 * chance:.1f}, EV: {betting.ev(chance, total):+.2f}")
        st.caption("Model doğrulanmadığı için bu değerlere dayanarak para yatırmayın.")
    else:
        st.error("Kupon olasılığı ve EV hesaplanmadı: YETERSİZ VERİ veya aynı maçtan seçim var.")
    st.caption("Kadro, sakatlık ve maç istatistiği verisi yok. Kazanç garantisi yoktur. 18+")
    if admin and st.button("Kuponu kaydet"):
        error = db.insert("coupons", {"selections": picks, "total_odds": total})
        st.error(error) if error else st.success("Kupon kaydedildi.")
else:
    st.info("Kupon boş.")
if admin:
    cards.section("Kayıtlı kuponlar")
    saved, error = db.fetch("coupons", 30)
    if error:
        st.error(error)
    for c in saved:
        with st.expander(f"{c['created_at'][:10]} | oran {c['total_odds']}"):
            st.dataframe(pd.DataFrame(c["selections"]).drop(columns=["uid", "p", "demo"], errors="ignore"), hide_index=True)
            if st.button("Kuponu sil", key=f"coupon{c['id']}"):
                db.delete("coupons", c["id"])
                st.rerun()
