"""Oyuncu verisi. Premier League: FPL API (ücretsiz, anahtarsız, resmî olmayan). Premier League şartları yalnızca özel ve kişisel kullanıma izin verir; bu yüzden arayüzde YALNIZCA yöneticiye gösterilir.
Diğer ligler: football-data.org gol krallığı (ücretsiz planda erişim doğrulanmadı). Veritabanına yazılmaz, yalnızca bellekte önbelleğe alınır."""
import requests
import streamlit as st
from models import players as parse
from services import football_api

FPL = "https://fantasy.premierleague.com/api/"
SOURCE = "Fantasy Premier League API (resmî olmayan)"


def _get(path):
    r = requests.get(FPL + path, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
    r.raise_for_status()
    return r.json()


@st.cache_data(ttl=3600, show_spinner="Oyuncu verisi alınıyor...")
def _boot():
    return parse.parse_fpl(_get("bootstrap-static/"))


@st.cache_data(ttl=21600, show_spinner=False)
def _history(pid: int, teams_key: str):
    _, teams = _boot()
    return parse.parse_history(_get(f"element-summary/{pid}/"), teams)


def fpl():
    """(oyuncular, takım_sözlüğü, hata)"""
    try:
        players, teams = _boot()
        return players, teams, None
    except Exception:
        return [], {}, "FPL kaynağına şu an ulaşılamıyor."


def fpl_history(pid: int):
    try:
        return _history(pid, "v1"), None
    except Exception:
        return [], "Maç geçmişi alınamadı."


@st.cache_data(ttl=21600, show_spinner=False)
def _scorers(code: str):
    data, error = football_api._get(f"/competitions/{code}/scorers", {"limit": 50})
    if error:
        raise RuntimeError(error)
    return [{"rank": i + 1, "name": s["player"].get("name", "?"), "team": s["team"].get("shortName") or s["team"].get("name", "?"),
             "crest": s["team"].get("crest"), "played": s.get("playedMatches"), "goals": s.get("goals"),
             "assists": s.get("assists"), "pens": s.get("penalties")} for i, s in enumerate(data.get("scorers", []))]


def scorers(league: str):
    code = next((c for c, n in football_api.CODES.items() if n == league), None)
    if not code:
        return [], "Bu organizasyon için ücretsiz oyuncu kaynağı yok."
    try:
        return _scorers(code), None
    except RuntimeError as e:
        return [], f"{e} Bu veri ücretsiz planda kapalı olabilir."
