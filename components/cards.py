"""VEL tasarım sistemi: tek yerde CSS ve bileşenler."""
import base64
import re
import unicodedata
from functools import lru_cache
from html import escape
from pathlib import Path
import streamlit as st
from core import database as db

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
:root{--bg:#0A0A0B;--s1:#111113;--s2:#17171A;--line:#222226;--tx:#ECECEE;--mu:#8B8B94;--red:#E5303C;--grn:#2EB67D;--amb:#D9A441}
.top,.pt,.sec,.kpi,.mr,.bar,.chip,.nb,h1,h2,h3,.stApp p{font-family:'Inter',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif}
[data-testid="stIconMaterial"],.material-symbols-rounded{font-family:'Material Symbols Rounded'!important}
.stApp{background:var(--bg);color:var(--tx)}
#MainMenu,footer{display:none!important}
[data-testid="stHeader"]{background:transparent}
.block-container{padding:3rem 14px 3rem!important;max-width:1000px}
h1,h2,h3{letter-spacing:-.01em;font-weight:700}
.top{display:flex;justify-content:flex-end;align-items:center;margin-bottom:10px}
.brand{font-weight:700;letter-spacing:.14em;font-size:12px}.brand i{display:inline-block;width:8px;height:8px;background:var(--red);margin-right:8px}
.chip{font-size:11px;color:var(--mu);border:1px solid var(--line);border-radius:99px;padding:3px 10px;white-space:nowrap}
.chip b{color:var(--grn)}.chip em{color:var(--red);font-style:normal;font-weight:600}
.pt{font-size:26px;font-weight:700;margin:2px 0 14px}
.sec{display:flex;align-items:center;gap:10px;margin:22px 0 8px;font-size:11px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--mu)}
.sec:after{content:"";flex:1;height:1px;background:var(--line)}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(82px,1fr));border:1px solid var(--line);border-radius:8px;background:var(--s1);overflow:hidden}
.kpi div{padding:12px;border-right:1px solid var(--line);border-bottom:1px solid var(--line);margin:-1px -1px 0 0}
.kpi b{display:block;font-size:19px;font-weight:600;font-variant-numeric:tabular-nums}
.kpi span{color:var(--mu);font-size:11px;text-transform:uppercase;letter-spacing:.06em}
.mr{display:grid;grid-template-columns:54px 1fr auto;gap:10px;align-items:center;padding:10px 12px;background:var(--s1);border:1px solid var(--line);border-radius:8px;margin-bottom:6px}
.mr.live{border-color:#4a1a1f}
.st{font-size:12px;color:var(--mu);line-height:1.25;font-variant-numeric:tabular-nums}.st b{color:var(--tx);font-size:13px}
.live .st b{color:var(--red)}.dot{display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--red);margin-right:4px;animation:p 1.6s infinite}
@keyframes p{50%{opacity:.25}}@media (prefers-reduced-motion:reduce){.dot{animation:none}}
.tm{display:flex;align-items:center;gap:8px;font-size:14px;font-weight:500;line-height:1.7;min-width:0}
.tm span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cr{width:18px;height:18px;object-fit:contain;flex:none}.ci{width:18px;height:18px;border-radius:50%;background:var(--s2);border:1px solid var(--line);font-size:8px;display:inline-flex;align-items:center;justify-content:center;color:var(--mu);flex:none}
.sc{font-size:15px;font-weight:700;text-align:right;line-height:1.7;font-variant-numeric:tabular-nums}
.mn{grid-column:1/-1;font-size:11px;color:var(--mu);border-top:1px solid var(--line);padding-top:6px}
.bar{margin:8px 0}.bar span{display:flex;justify-content:space-between;gap:8px;font-size:13px}.bar strong{font-variant-numeric:tabular-nums}
.bar i{display:block;height:5px;border-radius:3px;background:var(--s2);margin-top:5px;overflow:hidden}.bar b{display:block;height:100%;background:#C4C4CC}.bar b.hi{background:var(--red)}
.nb{display:inline-block;font-size:10px;font-weight:700;letter-spacing:.08em;color:var(--amb);border:1px solid #4a3a16;border-radius:4px;padding:1px 6px}
[data-testid="stExpander"]{border:1px solid var(--line)!important;border-radius:8px;background:var(--s1)}
.stButton button,[data-testid="stPageLink-NavLink"]{border-radius:6px}
.stButton button{background:var(--s2);border:1px solid var(--line);color:var(--tx)}.stButton button[kind="primary"]{background:var(--red);border-color:var(--red)}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:8px}
</style>"""


@st.cache_data(ttl=120)
def data_status():
    rows, error = db.select("api_usage", lambda q: q.eq("source", "football-data.org").eq("status_code", 200)
                            .order("id", desc=True).limit(1))
    if error:
        return False, "Veritabanı yok"
    return bool(rows), (rows[0]["called_at"][11:16] + " UTC") if rows else "Veri bekleniyor"


def header(title: str):
    ok, when = data_status()
    state = f"<b>●</b> Güncelleme {when}" if ok else f"<em>●</em> {when}"
    st.markdown(f'<div class="top"><span class="chip">{state}</span></div>'
                f'<div class="pt">{escape(title)}</div>', unsafe_allow_html=True)


def section(text: str):
    st.markdown(f'<div class="sec">{escape(str(text))}</div>', unsafe_allow_html=True)


def kpis(items: dict):
    html = "".join(f"<div><b>{escape(str(v))}</b><span>{escape(k)}</span></div>" for k, v in items.items())
    st.markdown(f'<div class="kpi">{html}</div>', unsafe_allow_html=True)


@lru_cache(maxsize=64)
def _local(name):
    """assets/crests/<takim-adi>.png varsa gömülü olarak kullanılır (örn. galatasaray.png)."""
    slug = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", name.lower()).encode("ascii", "ignore").decode()).strip("-")
    path = Path("assets/crests") / f"{slug}.png"
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode() if path.exists() else None


def _crest(url, name):
    url = url or _local(name)
    if url:
        return f'<img class="cr" loading="lazy" src="{escape(url)}" alt="">'
    return f'<span class="ci">{escape(name[:2].upper())}</span>'


def match_card(m, note: str = ""):
    live = m["state"] in ("IN_PLAY", "PAUSED")
    done = m["state"] == "FINISHED"
    left = (f'<span class="dot"></span><b>CANLI</b>' if live else "<b>MS</b>" if done
            else f'<b>{m["time"]}</b>') + f'<br>{m["date"]:%d.%m}'
    h, a = (m["score"].split("-") if "-" in str(m["score"]) else ("", ""))
    mn = f'<div class="mn">{escape(m["league"])}{" | " + escape(note) if note else ""}</div>'
    st.markdown(f'<div class="mr{" live" if live else ""}"><div class="st">{left}</div><div>'
                f'<div class="tm">{_crest(m.get("hc"), m["home"])}<span>{escape(m["home"])}</span></div>'
                f'<div class="tm">{_crest(m.get("ac"), m["away"])}<span>{escape(m["away"])}</span></div></div>'
                f'<div class="sc">{escape(h)}<br>{escape(a)}</div>{mn}</div>', unsafe_allow_html=True)


def bar(label: str, p: float, color: str = ""):
    p = max(0.0, min(p, 1.0))
    st.markdown(f'<div class="bar"><span>{escape(label)}<strong>%{100 * p:.0f}</strong></span>'
                f'<i><b class="{"hi" if p >= 0.6 else ""}" style="width:{100 * p:.0f}%"></b></i></div>', unsafe_allow_html=True)


def no_bet(text="NO BET"):
    st.markdown(f'<span class="nb">{escape(text)}</span>', unsafe_allow_html=True)
