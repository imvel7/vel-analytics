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


def header(title: str):
    st.title(title)


def kpis(items: dict):
    html = "".join(f"<div><b>{escape(str(v))}</b><span>{escape(k)}</span></div>"
                   for k, v in items.items())
    st.markdown(f'<div class="kpi">{html}</div>', unsafe_allow_html=True)


def match_card(m, note: str = ""):
    state = "" if m["state"] in ("TIMED", "SCHEDULED") else f" | {m['status']}"
    score = f"  {m['score']}" if m["score"] != "Veri mevcut değil" else ""
    extra = f"<br><small>{escape(note)}</small>" if note else ""
    st.markdown(f'<div class="match"><small>{escape(m["league"])} | {m["date"]:%d.%m} saat {m["time"]}{escape(state)}</small>'
                f'<br><b>{escape(m["name"] + score)}</b>{extra}</div>', unsafe_allow_html=True)
