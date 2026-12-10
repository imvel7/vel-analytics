from datetime import datetime, timedelta
import pandas as pd
from core.config import TZ, BIG_FOUR


def today():
    return datetime.now(TZ).date()


def demo_matches() -> pd.DataFrame:
    """Kurgusal fikstür. Gerçek maç değildir."""
    pairs = [("Süper Lig", t, f"Demo Rakip {i}") for i, t in enumerate(BIG_FOUR, 1)]
    for league in ["Premier League", "La Liga", "Serie A", "Bundesliga", "Ligue 1",
                   "UEFA Şampiyonlar Ligi", "UEFA Avrupa Ligi", "UEFA Konferans Ligi"]:
        pairs.append((league, f"{league} Demo A", f"{league} Demo B"))
    rows = [{"id": i, "date": today() + timedelta(days=i % 3), "time": f"{17 + i % 5}:00",
             "league": lg, "home": h, "away": a, "name": f"{h} - {a}"}
            for i, (lg, h, a) in enumerate(pairs)]
    return pd.DataFrame(rows)


def success_rate(rows: list):
    done = [r for r in rows if r.get("status") in ("won", "lost")]
    if not done:
        return None, 0
    return 100 * sum(r["status"] == "won" for r in done) / len(done), len(done)


def combined_odds(selections: list) -> float:
    total = 1.0
    for s in selections:
        total *= float(s["odd"])
    return round(total, 2) if selections else 0.0
