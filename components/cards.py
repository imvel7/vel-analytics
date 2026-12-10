from html import escape
import streamlit as st

CSS = """<style>
h1,h2,h3{font-family:'Arial Narrow','Roboto Condensed',sans-serif;letter-spacing:0}
h1{border-left:6px solid #E10600;padding-left:12px!important}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:8px}
.kpi div{background:#17171B;border-bottom:2px solid #E10600;border-radius:6px;padding:12px}
.kpi b{display:block;font-size:1.6rem}.kpi span{color:#A1A1AA;font-size:.85rem}
.match{background:#17171B;border-radius:6px;padding:12px;margin-bottom:6px}
.match small{color:#A1A1AA}
.demo{background:#E10600;color:#fff;border-radius:3px;padding:1px 6px;font-size:.7rem;font-weight:700}
</style>"""


def header(title: str, demo: bool = False):
    st.title(title)
    if demo:
        st.markdown('<span class="demo">DEMO VERİSİ</span> Maçlar kurgusaldır.',
                    unsafe_allow_html=True)


def kpis(items: dict):
    html = "".join(f"<div><b>{escape(str(v))}</b><span>{escape(k)}</span></div>"
                   for k, v in items.items())
    st.markdown(f'<div class="kpi">{html}</div>', unsafe_allow_html=True)


def match_card(m):
    st.markdown(f'<div class="match"><span class="demo">DEMO VERİSİ</span> '
                f'<small>{escape(m["league"])}, {m["date"]:%d.%m} {m["time"]}</small><br>'
                f'<b>{escape(m["name"])}</b></div>', unsafe_allow_html=True)
