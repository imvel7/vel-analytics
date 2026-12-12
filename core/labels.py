"""Teknik pazar adlarını günlük dile çevirir."""

MARKET = {"Maç sonucu": "Maç sonucu", "Çifte şans": "Çifte şans", "İlk yarı sonucu": "İlk yarı sonucu",
          "Karşılıklı gol": "İki takım da gol atar mı?"}


def market_name(market):
    if market.startswith("Gol "):
        return f"Toplam gol ({market[4:]} alt/üst)"
    return MARKET.get(market, market)


def choice(market, selection, home="Ev sahibi", away="Deplasman"):
    names = {"1": f"{home} kazanır", "X": "Beraberlik", "2": f"{away} kazanır",
             "1X": f"{home} yenilmez", "X2": f"{away} yenilmez", "12": "Beraberlik olmaz",
             "Var": "Evet, ikisi de atar", "Yok": "Hayır"}
    if market.startswith("Gol "):
        line = int(float(market[4:]))
        return f"{line + 1} gol veya fazlası" if selection == "Üst" else f"En fazla {line} gol"
    return names.get(selection, f"{market} {selection}")


def live_state(status: str, utc_iso: str, now) -> str:
    """Planlı görünen ama başlamış maçı 'STARTED' say (kaynağı canlı bilgi vermiyorsa)."""
    if status in ("TIMED", "SCHEDULED"):
        from datetime import datetime
        age = (now - datetime.fromisoformat(utc_iso.replace("Z", "+00:00"))).total_seconds()
        if 0 <= age <= 8100:  # 135 dakika
            return "STARTED"
    return status
