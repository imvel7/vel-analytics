from datetime import datetime, timezone
import streamlit as st
from core import betting, database as db, data_manager as dm
from models import goals
from services import odds_api


def pick(prefix: str, is_admin: bool):
    """Lig ve maç seçimi -> (maç bilgisi, son oranlar, model sonucu)."""
    league = st.selectbox("Lig", list(odds_api.SPORTS), key=prefix + "league")
    fixtures, error = dm.load_matches(dm.today())
    if error:
        st.error(error)
    now = datetime.now(timezone.utc).isoformat()
    listed, error = db.select("odds", lambda q: q.eq("league", league).gte("kickoff", now)
                              .eq("selection", "1").order("id", desc=True).limit(1000))
    if error:
        st.error(error)
    f = fixtures[(fixtures["league"] == league) & fixtures["state"].isin(["TIMED", "SCHEDULED"])]
    matches = {r["name"]: r for r in f.to_dict("records")}
    for r in listed:
        if r["origin"] == "api" or is_admin:
            matches.setdefault(r["match_name"], {"id": r["fixture_id"], "name": r["match_name"],
                "league": league, "utc": r["kickoff"], "home": None, "away": None})
    name = st.selectbox("Maç", list(matches), key=prefix + "match")
    if name is None:
        st.info("Veri mevcut değil. Yönetici oran çekebilir.")
        return None, [], None
    match = matches[name]
    rows, _ = db.select("odds", lambda q: q.eq("league", league).eq("match_name", name)
                        .order("id", desc=True).limit(1000))
    rows = betting.latest([r for r in rows if r["origin"] == "api" or is_admin])
    result = None
    if match["home"]:
        history, _ = dm.league_history(league)
        result = goals.predict(history, match["home"], match["away"], goals.when({"utc_date": match["utc"]}))
    return match, rows, result
