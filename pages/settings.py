import streamlit as st
from components import cards
from core import database as db
from core.config import VERSION, secret
from services import football_api, odds_api, telegram_service

cards.header("Ayarlar")
_, error = db.fetch("predictions", 1)
cards.section("Bağlantılar")
for key in ["SUPABASE_URL", "SUPABASE_KEY", "ADMIN_PIN", "FOOTBALL_DATA_TOKEN", "ODDS_API_KEY"]:
    st.write(f"{key}: {'Tanımlı' if secret(key) else 'Eksik'}")
st.error(error) if error else st.success("Supabase bağlantısı çalışıyor.")
cards.section("Veri kaynakları")
st.write(f"Futbol: {football_api.status()}\n\nOran: {odds_api.status()}\n\n"
         f"Telegram: {telegram_service.status()}")
from datetime import datetime, time
from core.config import TZ
midnight = datetime.combine(datetime.now(TZ).date(), time.min, TZ)
for label, since in [("Bugün", midnight), ("Bu ay", midnight.replace(day=1))]:
    res, _ = db.select("api_usage", lambda q: q.gte("called_at", since.isoformat()).limit(1000))
    st.write(f"API isteği, {label.lower()}: {len(res)}")
st.caption("football-data.org ücretsiz plan: 10 istek/dakika. The Odds API: ayda 500 kredi. Sayaçlar iki kaynağın toplamıdır.")
last, _ = db.select("api_usage", lambda q: q.eq("source", football_api.SOURCE).eq("status_code", 200).order("id", desc=True).limit(1))
st.write("Son başarılı güncelleme: " + (f"{datetime.fromisoformat(last[0]['called_at']).astimezone(TZ):%d.%m.%Y %H:%M}" if last else "Veri mevcut değil"))
cards.section("Aktif ligler")
st.write(", ".join(football_api.CODES.values()))
st.caption("Veri yok: Süper Lig, Avrupa Ligi, Konferans Ligi.")
cards.section("Tema")
st.write("Siyah-kırmızı. Renkler .streamlit/config.toml dosyasından değiştirilir.")
cards.section("Sistem")
st.write(f"Sürüm {VERSION}. Uygulama çalışıyor.")

cards.section("Telegram botu")
cards.rows([("Durum", telegram_service.status()), ("Komutlar", "/today /live /analysis /goals /corners /odds /status"),
            ("Bildirim", "/bildirim gunluk|canli|rapor ac|kapat"), ("Yanıt süresi", "15 dakikaya kadar gecikebilir")])
