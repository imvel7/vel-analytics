"""Sitenin kupon önerisi: en olası seçimler. Value bet değildir."""
ALLOWED = ("Maç sonucu", "Gol 1.5", "Gol 2.5", "Gol 3.5", "Karşılıklı gol")


def suggest(items, size=3, minimum=0.60):
    """items: [(maç bilgisi, model sonucu)]. Her maçtan en fazla bir seçim."""
    picks = []
    for match, result in items:
        if not result.get("ok"):
            continue
        good = [p for p in result["picks"] if p["market"] in ALLOWED and not p["no_bet"]
                and minimum <= p["p"] <= 0.88]
        if good:
            best = max(good, key=lambda p: p["p"])
            picks.append({"match": match["name"], "market": best["market"], "selection": best["pick"], "p": best["p"]})
    picks = sorted(picks, key=lambda p: -p["p"])[:size]
    return picks if len(picks) >= 2 else []
