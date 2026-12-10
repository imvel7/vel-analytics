import streamlit as st
from core.config import VERSION


def render():
    st.logo("assets/logo.svg", size="large")
    pages = [st.Page(f"pages/{f}.py", title=t, icon=f":material/{i}:") for f, t, i in [
        ("dashboard", "Dashboard", "dashboard"), ("matches", "Maçlar", "sports_soccer"),
        ("analysis", "Analiz Merkezi", "analytics"), ("odds", "Oran Merkezi", "percent"),
        ("coupons", "Kupon Oluşturucu", "receipt_long"),
        ("history", "Tahmin Geçmişi", "history"), ("settings", "Ayarlar", "settings")]]
    nav = st.navigation(pages)
    st.sidebar.caption(f"{VERSION}. Bilgi amaçlıdır, kazanç garantisi vermez. 18+")
    return nav
