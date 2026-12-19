"""data/history.csv.gz (Actions üretir). Dosya yoksa boş döner; sayfalar eski yola düşer."""
import gzip
from pathlib import Path
import streamlit as st
from models import history as hm
from services import stats

PATH = Path("data/history.csv.gz")


@st.cache_data(ttl=21600, show_spinner=False)
def _file():
    if not PATH.exists():
        return []
    with gzip.open(PATH, "rt", encoding="utf-8") as f:
        return hm.parse(f.read())


def available() -> bool:
    return PATH.exists()


def rows(league: str):
    """Geçmiş sezonlar + güncel sezon (aynı biçim). Dosya yoksa boş liste."""
    base = [r for r in _file() if r["league"] == league]
    if not base:
        return []
    current, _ = stats.season(league)
    return hm.merge(base, current)
