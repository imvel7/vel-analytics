import streamlit as st
from core import database as db
from core.config import VERSION

NAV = [("dashboard", "Ana Sayfa", "dashboard"), ("matches", "Maçlar", "sports_soccer"), ("league", "Lig Merkezi", "leaderboard"),
       ("team", "Takımlar", "groups"), ("players", "Oyuncular", "person"), ("compare", "Karşılaştırma", "compare_arrows"),
       ("analysis", "Analiz Merkezi", "analytics"), ("report", "Günün Raporu", "auto_awesome"),
       ("model_performance", "Model Performansı", "monitoring"), ("odds", "Oran Merkezi", "percent"),
       ("coupons", "Kupon", "receipt_long"), ("history", "Geçmiş", "history"), ("settings", "Ayarlar", "settings")]


def render():
    st.logo("assets/logo.svg", size="medium")
    nav = st.navigation([st.Page(f"pages/{f}.py", title=t, icon=f":material/{i}:") for f, t, i in NAV])
    with st.sidebar.expander("Yönetici girişi"):
        db.admin_login()
    st.sidebar.caption(f"{VERSION}. Bilgi amaçlıdır, kazanç garantisi vermez. 18+")
    return nav
