import streamlit as st
from core import database as db
from core.config import VERSION

NAV = [("dashboard", "Ana Sayfa", "dashboard", "Ana"), ("matches", "Maçlar", "sports_soccer", "Maçlar"),
       ("analysis", "Maç Analizi", "analytics", "Analiz"), ("odds", "Oranlar", "percent", "Oranlar"),
       ("coupons", "Kuponum", "receipt_long", "Kupon"), ("history", "Geçmiş", "history", "Geçmiş"),
       ("settings", "Ayarlar", "settings", "Ayarlar")]


def render():
    st.logo("assets/logo.svg", size="large")
    pages = [st.Page(f"pages/{f}.py", title=t, icon=f":material/{i}:") for f, t, i, _ in NAV]
    nav = st.navigation(pages, position="hidden")
    with st.container(key="bnav"):  # alt gezinme çubuğu
        for col, page, (_, _, icon, short) in zip(st.columns(5), pages[:5], NAV):
            col.page_link(page, label=short, icon=f":material/{icon}:")
    with st.sidebar:
        st.caption("Diğer")
        st.page_link(pages[5], label="Geçmiş", icon=":material/history:")
        st.page_link(pages[6], label="Ayarlar", icon=":material/settings:")
        with st.expander("Yönetici girişi"):
            db.admin_login()
        st.caption(f"{VERSION}. Bilgi amaçlıdır, kazanç garantisi vermez. 18+")
    return nav
