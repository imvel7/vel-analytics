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
.stApp{background:radial-gradient(900px 500px at 100% 0,#2a0f3d55,transparent),radial-gradient(700px 500px at 0 40%,#3d0f1455,transparent),#09090B}
h1{border:0!important;padding-left:0!important;background:linear-gradient(90deg,#ff2d2d,#ff8a00,#c33cff,#ff2d2d);background-size:300% 100%;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:flow 8s linear infinite}
@keyframes flow{to{background-position:300% 0}}
@media (prefers-reduced-motion:reduce){h1{animation:none}}
.match{border-left:4px solid #ff5a36;background:linear-gradient(110deg,#1d1520,#151a26)}
.kpi div{background:linear-gradient(140deg,#23151f,#161c2b);border-bottom-color:#ff8a00}
.bar{margin:6px 0}.bar span{display:flex;justify-content:space-between;gap:8px}
.bar i{display:block;height:10px;border-radius:5px;background:#26262d;overflow:hidden}.bar b{display:block;height:100%}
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


def bar(label: str, p: float, color: str = ""):
    color = color or ("#12B886" if p >= 0.6 else "#F2B705" if p >= 0.4 else "#E5484D")
    st.markdown(f'<div class="bar"><span>{escape(label)}<strong>%{100 * p:.0f}</strong></span>'
                f'<i><b style="width:{max(0, min(100 * p, 100)):.0f}%;background:{color}"></b></i></div>', unsafe_allow_html=True)
