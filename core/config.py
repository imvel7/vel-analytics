import os
from zoneinfo import ZoneInfo
import streamlit as st

APP_NAME, VERSION = "VEL ANALYTICS", "v1.0"
TZ = ZoneInfo("Europe/Istanbul")
BIG_FOUR = ["Galatasaray", "Fenerbahçe", "Beşiktaş", "Trabzonspor"]
LEAGUES = ["Premier League", "La Liga", "Serie A", "Bundesliga", "Ligue 1",
           "UEFA Şampiyonlar Ligi", "UEFA Avrupa Ligi", "UEFA Konferans Ligi",
           "Süper Lig"]
MARKETS = {
    "Maç sonucu": ["1", "X", "2"],
    "Gol 2.5": ["Üst", "Alt"],
    "Karşılıklı gol": ["Var", "Yok"],
    "Korner 9.5": ["Üst", "Alt"],
    "Kart 4.5": ["Üst", "Alt"],
}


def secret(name: str) -> str:
    try:
        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:  # secrets.toml yoksa ortam değişkenine bak
        pass
    return os.getenv(name, "")
