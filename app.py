import streamlit as st
from components import cards, sidebar

st.set_page_config(page_title="VEL ANALYTICS", page_icon="⚽", layout="centered", initial_sidebar_state="collapsed")
st.markdown(cards.CSS, unsafe_allow_html=True)
sidebar.render().run()
