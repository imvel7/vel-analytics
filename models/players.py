"""FPL verisini temiz sözlüklere çevirir. Eksik alan None kalır, sıfıra çevrilmez."""
POS = {1: "Kaleci", 2: "Defans", 3: "Orta saha", 4: "Forvet"}
UNAVAILABLE = ["Şut ve isabetli şut", "Büyük şans / kaçan büyük şans", "Pas ve pas isabeti", "Kilit pas",
               "Top kapma ve top kesme", "Hava topu", "Yaş, boy, uyruk, fotoğraf"]


def num(v):
    try:
        return None if v is None or v == "" else float(v)
    except (TypeError, ValueError):
        return None


def parse_fpl(boot: dict):
    teams = {t["id"]: t.get("short_name") or t.get("name") for t in boot.get("teams", [])}
    players = []
    for e in boot.get("elements", []):
        players.append({"id": e["id"], "name": f"{e.get('first_name', '')} {e.get('second_name', '')}".strip() or e.get("web_name", "?"),
                        "web": e.get("web_name", "?"), "team": teams.get(e.get("team"), "?"), "pos": POS.get(e.get("element_type"), "?"),
                        "number": e.get("squad_number"), "minutes": e.get("minutes"), "starts": e.get("starts"),
                        "goals": e.get("goals_scored"), "assists": e.get("assists"), "yellow": e.get("yellow_cards"),
                        "red": e.get("red_cards"), "xg": num(e.get("expected_goals")), "xa": num(e.get("expected_assists")),
                        "cs": e.get("clean_sheets"), "saves": e.get("saves")})
    return players, teams


def per90(value, minutes):
    """90 dakika başına değer; 180 dakikadan az oynayanlar için None (güvenilmez)."""
    return None if value is None or not minutes or minutes < 180 else value * 90 / minutes


def parse_history(summary: dict, teams: dict):
    return [{"gw": h.get("round"), "opp": teams.get(h.get("opponent_team"), "?"), "home": h.get("was_home"),
             "minutes": h.get("minutes"), "goals": h.get("goals_scored"), "assists": h.get("assists"),
             "yellow": h.get("yellow_cards"), "red": h.get("red_cards"), "xg": num(h.get("expected_goals")),
             "xa": num(h.get("expected_assists"))} for h in summary.get("history", [])]
