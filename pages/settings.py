import streamlit as st
from components import cards
from core import database as db
from core.config import LEAGUES, BIG_FOUR, VERSION, secret
from services import football_api, odds_api, telegram_service

cards.header("Ayarlar")
_, error = db.fetch("predictions", 1)
st.subheader("Bağlantılar")
for key in ["SUPABASE_URL", "SUPABASE_KEY", "ADMIN_PIN"]:
    st.write(f"{key}: {'Tanımlı' if secret(key) else 'Eksik'}")
st.error(error) if error else st.success("Supabase bağlantısı çalışıyor.")
st.subheader("Veri kaynakları")
st.write(f"Futbol: {football_api.status()}\n\nOran: {odds_api.status()}\n\n"
         f"Telegram: {telegram_service.status()}")
st.subheader("Aktif ligler")
st.write(", ".join(LEAGUES))
st.caption("Süper Lig kapsamı: " + ", ".join(BIG_FOUR))
st.subheader("Tema")
st.write("Siyah-kırmızı. Renkler .streamlit/config.toml dosyasından değiştirilir.")
st.subheader("Sistem")
st.write(f"Sürüm {VERSION}. Uygulama çalışıyor.")
