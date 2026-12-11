import os
from zoneinfo import ZoneInfo
import streamlit as st

APP_NAME, VERSION = "VEL ANALYTICS", "v1.0"
TZ = ZoneInfo("Europe/Istanbul")
BIG_FOUR = ["Galatasaray", "Fenerbahçe", "Beşiktaş", "Trabzonspor"]
LEAGUES = ["Premier League", "La Liga", "Serie A", "Bundesliga", "Ligue 1",
           "UEFA Şampiyonlar Ligi", "UEFA Avrupa Ligi", "UEFA Konferans Ligi",
           "Süper Lig"]
OU = ["Üst", "Alt"]
MARKETS = {"Maç sonucu": ["1", "X", "2"], "Çifte şans": ["1X", "12", "X2"],
           "Karşılıklı gol": ["Var", "Yok"],
           **{f"Gol {n}.5": OU for n in range(5)},
           **{f"{t} golü {n}.5": OU for t in ("Ev", "Dep.") for n in range(3)},
           **{m: OU for m in ["Korner 8.5", "Korner 9.5", "Korner 10.5", "Ev korneri 4.5",
                              "Dep. korneri 4.5", "Kart 3.5", "Kart 4.5", "Şut 24.5", "İsabetli şut 8.5"]}}


def secret(name: str) -> str:
    try:
        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:  # secrets.toml yoksa ortam değişkenine bak
        pass
    return os.getenv(name, "")
