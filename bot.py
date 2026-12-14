"""VEL ANALYTICS Telegram botu. GitHub Actions her çalıştırmada bir tur atar."""
from datetime import timedelta
import requests
from core import betting, data_manager as dm, database as db, labels
from core.config import BIG_FOUR, secret
from models import counts, coupon, evaluation, goals
from services import football_api, stats

NOTE = "\nTahminler kanıtlanmadı, bahis önerisi değildir. 18+"
HELP = ("/today bugünün maçları\n/live canlı maçlar\n/analysis öne çıkan tahminler\n/goals gol tahminleri\n"
        "/corners korner tahminleri\n/odds ortalama oranlar\n/status sistem durumu\n/id sohbet numaranız\n"
        "/bildirim gunluk|canli|rapor ac|kapat\n/stop aboneliği ve kaydınızı siler" + NOTE)


def api(method: str, **data):
    try:  # hata metni token içeren adresi barındırır; asla yazdırma
        r = requests.post(f"https://api.telegram.org/bot{secret('TELEGRAM_BOT_TOKEN')}/{method}", json=data, timeout=30)
        return r.json()
    except Exception as e:
        print("Telegram hatası:", type(e).__name__)
        return {"ok": False}


def send(chat: int, text: str):
    r = api("sendMessage", chat_id=chat, text=text[:4000])
    if r.get("error_code") == 403:  # bot engellenmiş
        db.delete_where("telegram_users", "chat_id", chat)


def upcoming(limit=8):
    m, _ = dm.load_matches(dm.today(), dm.today() + timedelta(days=3))
    return m[m["state"].isin(["TIMED", "SCHEDULED"])].head(limit)


def analyses(limit=8):
    out, history = [], {}
    for _, m in upcoming(limit).iterrows():
        if m["league"] not in history:
            history[m["league"]] = dm.league_history(m["league"])[0]
        out.append((m, goals.predict(history[m["league"]], m["home"], m["away"], goals.when({"utc_date": m["utc"]}))))
    return out


def lines(m):
    return [f"{r['date']:%d.%m} {r['time']} {r['name']}" + (f" {r['score']}" if r["state"] not in ("TIMED", "SCHEDULED") else "")
            for _, r in m.iterrows()]


def command(name: str) -> str:
    if name in ("/today", "/live"):
        m, error = dm.load_matches(dm.today(), dm.today())
        if name == "/live":
            m = m[m["state"].isin(["IN_PLAY", "PAUSED", "STARTED"])]
        return "\n".join(lines(m.head(40))) or error or "Veri yok."
    if name in ("/analysis", "/goals"):
        out = []
        for m, r in analyses():
            if not r["ok"]:
                continue
            if name == "/goals":
                p = next(p for p in r["picks"] if p["market"] == "Gol 2.5")
                out.append(f"{m['name']}: beklenen {sum(r['xg']):.1f} gol, 3+ gol %{100 * p['probs']['Üst']:.0f}")
            else:
                good = [p for p in r["picks"] if p["market"] in coupon.ALLOWED and not p["no_bet"]]
                if good:
                    p = max(good, key=lambda p: p["p"])
                    out.append(f"{m['name']}: {labels.choice(p['market'], p['pick'], m['home'], m['away'])} "
                               f"%{100 * p['p']:.0f} (güven {r['confidence']})")
        return "\n".join(out) + NOTE if out else "Yeterli veri olan tahmin yok."
    if name == "/corners":
        out = []
        for _, m in upcoming().iterrows():
            rows, error = stats.season(m["league"])
            data = {} if error else counts.predict(rows, m["home"], m["away"], m["utc"].replace("Z", "+00:00"))
            for label in ("Korner", "Kart"):
                if label in data:
                    line, p = list(data[label]["lines"].items())[0]
                    out.append(f"{m['name']} {label}: beklenen {data[label]['total']:.1f}, {int(line) + 1}+ %{100 * p:.0f} (doğrulanmadı)")
        return "\n".join(out) + NOTE if out else "Veri yok."
    if name == "/odds":
        now = dm.now().isoformat()
        rows, _ = db.select("odds", lambda q: q.eq("origin", "api").eq("market", "Maç sonucu")
                            .gte("kickoff", now).order("id", desc=True).limit(1000))
        by = {}
        for r in betting.latest(rows):
            by.setdefault(r["match_name"], {}).setdefault(r["selection"], []).append(float(r["odd"]))
        out = [f"{k}: " + " | ".join(f"{s} {sum(v[s]) / len(v[s]):.2f}" for s in "1X2" if s in v)
               for k, v in list(by.items())[:10]]
        newest = max((r["updated_at"] for r in rows), default="")[:16].replace("T", " ")
        return f"Ortalama oranlar (en son {newest} UTC):\n" + "\n".join(out) if out else "Güncel oran verisi yok."
    if name == "/status":
        return f"Futbol verisi: {football_api.status()}\nBot çalışıyor. Yanıtlar 15 dakika veya daha geç gelebilir."
    return HELP


def handle_updates():
    updates = api("getUpdates", timeout=0, limit=50).get("result", [])
    done = set()
    for u in updates:
        msg = u.get("message") or {}
        chat, words = msg.get("chat", {}), (msg.get("text") or "").split()
        if not words or chat.get("type") != "private":
            continue
        cid, name = chat["id"], words[0].split("@")[0].lower()
        if (cid, name) in done and name != "/bildirim":
            continue
        done.add((cid, name))
        if name == "/start":
            db.upsert_new("telegram_users", [{"chat_id": cid}], "chat_id")
            reply = "VEL ANALYTICS'e hoş geldiniz.\n" + HELP
        elif name == "/stop":
            db.delete_where("telegram_users", "chat_id", cid)
            reply = "Aboneliğiniz ve kaydınız silindi."
        elif name == "/id":
            reply = f"Sohbet numaranız: {cid}"
        elif name == "/bildirim":
            if len(words) == 3 and words[1] in ("gunluk", "canli", "rapor") and words[2] in ("ac", "kapat"):
                db.upsert_new("telegram_users", [{"chat_id": cid}], "chat_id")
                error = db.update_where("telegram_users", "chat_id", cid, {words[1]: words[2] == "ac"})
                reply = "Kaydedilemedi." if error else "Tercih kaydedildi."
            else:
                reply = "Örnek: /bildirim canli ac"
        else:
            reply = command(name)
        send(cid, reply)
    if updates:  # işlenenleri onayla
        api("getUpdates", offset=updates[-1]["update_id"] + 1, timeout=0, limit=1)


def once(key: str, chats: list, make):
    """Aynı bildirimi ikinci kez göndermez."""
    seen, error = db.select("telegram_sent", lambda q: q.eq("key", key))
    if error or seen or not chats:
        return
    text = make()
    if text and not db.insert("telegram_sent", {"key": key}):
        for cid in chats:
            send(cid, text)


def settle():
    rows, _ = db.select("predictions", lambda q: q.eq("status", "pending").gt("fixture_id", 0).limit(500))
    for r in rows:
        found, _ = db.select("fixtures", lambda q: q.eq("id", r["fixture_id"]))
        won = evaluation.outcome(r["market"], r["selection"], found[0]) if found else None
        if won is not None:
            db.update("predictions", r["id"], {"status": "won" if won else "lost",
                      "actual_result": f"{found[0]['ft_home']}-{found[0]['ft_away']}"})


def coupon_messages(admin: int):
    """Kuponlar yalnızca yöneticiye gider."""
    coupons, _ = db.fetch("coupons", 10)
    for c in coupons:
        picks = c["selections"]
        once(f"coupon:{c['id']}", [admin], lambda: f"Kayıtlı kupon, oran {c['total_odds']}:\n" + "\n".join(
            f"{p['match']}: {p['market']} {p['selection']}" for p in picks))
        results = []
        for p in picks:
            home, _, away = p["match"].partition(" - ")
            found, _ = db.select("fixtures", lambda q: q.eq("home", home).eq("away", away).eq("status", "FINISHED")
                                 .gte("utc_date", c["created_at"]).limit(1))
            results.append(evaluation.outcome(p["market"], p["selection"], found[0]) if found else None)
        if results and (False in results or None not in results):
            once(f"couponresult:{c['id']}", [admin], lambda: f"Kupon (oran {c['total_odds']}): "
                 + ("TUTMADI" if False in results else "TUTTU"))


def report():
    rows, _ = db.fetch("predictions", 500)
    rate, n = dm.success_rate(rows)
    if not n:
        return None
    return f"Haftalık rapor: {n} sonuçlanan tahmin, isabet %{rate:.1f}." + (" Örneklem küçük, güvenilir değil." if n < 100 else "")


def notify():
    users, _ = db.select("telegram_users", lambda q: q.limit(1000))
    group = lambda pref: [u["chat_id"] for u in users if u[pref]]
    now = dm.now()
    m, error = dm.load_matches(dm.today(), dm.today())  # fikstür ve sonuçları da günceller
    settle()
    if now.hour >= 9:
        once(f"daily:{dm.today()}", group("gunluk"), lambda: None if m.empty else
             f"Bugün {len(m)} maç:\n" + "\n".join(lines(m.head(20))) + "\n\nTahminler: /analysis  /goals  /corners")
    for _, r in m.iterrows():
        big = r["home"] in BIG_FOUR or r["away"] in BIG_FOUR or r["league"] == "UEFA Şampiyonlar Ligi"
        if not big:
            continue  # bildirim kalabalığını önle
        if r["state"] in ("IN_PLAY", "PAUSED"):
            once(f"score:{r['id']}:{r['score']}", group("canli"), lambda: f"Canlı (gecikmeli): {r['name']} {r['score']}")
        elif r["state"] == "FINISHED":
            once(f"end:{r['id']}", group("canli"), lambda: f"Maç sonu: {r['name']} {r['score']}")
        elif now.strftime("%H:%M") <= r["time"] <= (now + timedelta(minutes=45)).strftime("%H:%M"):
            once(f"start:{r['id']}", group("canli"), lambda: f"Birazdan: {r['time']} {r['name']}")
    if now.weekday() == 0 and now.hour >= 10:
        once(f"report:{now:%G-%V}", group("rapor"), report)
    admin = secret("TELEGRAM_ADMIN_ID")
    if admin.lstrip("-").isdigit():
        coupon_messages(int(admin))
        if error:
            once(f"apierror:{dm.today()}", [int(admin)], lambda: f"Veri uyarısı: {error}")


if __name__ == "__main__":
    if not (secret("TELEGRAM_BOT_TOKEN") and secret("SUPABASE_URL")):
        raise SystemExit("TELEGRAM_BOT_TOKEN veya Supabase ayarı eksik.")
    handle_updates()
    notify()
