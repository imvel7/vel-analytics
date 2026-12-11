import streamlit as st
from core import database as db
from core.config import VERSION


def render():
    st.logo("assets/logo.svg", size="large")
    pages = [st.Page(f"pages/{f}.py", title=t, icon=f":material/{i}:") for f, t, i in [
        ("dashboard", "Ana Sayfa", "dashboard"), ("matches", "Maçlar", "sports_soccer"),
        ("analysis", "Maç Analizi", "analytics"), ("odds", "Oranlar", "percent"),
        ("coupons", "Kuponum", "receipt_long"),
        ("history", "Geçmiş", "history"), ("settings", "Ayarlar", "settings")]]
    nav = st.navigation(pages)
    st.sidebar.caption(f"{VERSION}. Bilgi amaçlıdır, kazanç garantisi vermez. 18+")
    with st.sidebar.expander("Yönetici girişi"):
        db.admin_login()
    return nav
