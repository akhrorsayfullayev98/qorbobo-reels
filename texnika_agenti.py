#!/usr/bin/env python3
"""Maishiy texnika videolarini har kuni belgilangan vaqtda bittadan Instagramga joylaydi.

Navbat: texnika/navbat.json. Tayyor video GitHub Releases'da (teg: texnika-<slug>), izohi uning holati:
  tayyor               navbatda, joylanadi
  joylanmoqda KUN      Instagramga yuborilyapti (shu holatda qolib ketsa, qayta joylanmaydi: avval Instagramni ko'ring)
  joylandi RAQAM KUN   joylangan
  yaroqsiz             joylanmaydi
GitHub jadvali ancha kechikadi, shuning uchun tez-tez ishga tushadi, lekin kuniga bittadan ko'p joylamaydi.

  python3 texnika_agenti.py          vaqti kelgan bo'lsa joylaydi
  python3 texnika_agenti.py --holat  faqat navbatni ko'rsatadi
  python3 texnika_agenti.py --hozir  vaqtni kutmaydi (kuniga bitta qoidasi qoladi)
"""
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from instagram import ApiError, Instagram, gh, publish

HERE = Path(__file__).resolve().parent
TOSHKENT = timezone(timedelta(hours=5))
VAQT = os.environ.get("VAQT") or "17:43"  # Toshkent vaqti
OXIRI = "22:00"  # bundan kech qolsa, ertaga joylaydi
KUTISH = timedelta(minutes=55)  # shundan erta ishga tushsa, kutmaydi: keyingi ishga tushish joylaydi


def hozir():
    return datetime.now(TOSHKENT)


def navbat():
    return json.loads((HERE / "texnika" / "navbat.json").read_text(encoding="utf-8"))


def holat(slug):
    r = gh("release", "view", f"texnika-{slug}", "--json", "body,assets", check=False)
    if r.returncode:
        if "not found" in r.stderr.lower():
            return None
        sys.exit(f"GitHub xatosi: {r.stderr.strip()}")  # noaniq holatda joylamaymiz
    d = json.loads(r.stdout)
    body = d["body"].strip()
    if body == "tayyor" and not any(a["name"] == f"{slug}.mp4" for a in d["assets"]):
        return "video yo'q"
    return body


def belgi(slug, matn):
    for _ in range(3):
        if gh("release", "edit", f"texnika-{slug}", "--notes", matn, check=False).returncode == 0:
            return True
        time.sleep(5)
    return False


def main():
    kun = hozir().date().isoformat()
    holatlar = [(v, holat(v["slug"])) for v in navbat()]
    for v, h in holatlar:
        print(f"{v['nom']}: {h or 'hali yasalmagan'}", flush=True)
    if "--holat" in sys.argv:
        return
    if any(h and h.startswith("joyl") and h.split()[-1] == kun for _, h in holatlar):
        print("Bugungi video joylangan.")
        return
    tayyor = [v for v, h in holatlar if h == "tayyor"]
    if not tayyor:
        print("Tayyor video yo'q.")
        return
    if "--hozir" not in sys.argv:
        soat, daqiqa = map(int, VAQT.split(":"))
        qoldi = hozir().replace(hour=soat, minute=daqiqa, second=0, microsecond=0) - hozir()
        if hozir().strftime("%H:%M") >= OXIRI:
            print("Bugungi vaqt o'tdi, ertaga joylanadi.")
            return
        if qoldi > KUTISH:
            print(f"Hali erta: soat {VAQT} da joylanadi.")
            return
        if qoldi > timedelta(0):
            print(f"Soat {VAQT} gacha kutaman.", flush=True)
            time.sleep(qoldi.total_seconds())
    slug = tayyor[0]["slug"]
    izoh = (HERE / "texnika" / slug / "izoh.txt").read_text(encoding="utf-8").strip()
    token = os.environ.get("IG_TOKEN", "").strip()
    if not token:
        sys.exit("IG_TOKEN kiritilmagan.")
    if holat(slug) != "tayyor":  # kutish paytida to'xtatilgan bo'lishi mumkin
        sys.exit(f"{slug}: holati o'zgargan, joylanmadi.")

    def boshlandi():  # Instagramga chiqarishdan oldin belgilanadi: uzilib qolsa ham ikkinchi marta chiqmaydi
        if not belgi(slug, f"joylanmoqda {kun}"):
            sys.exit("Belgi qo'yilmadi, joylanmadi. Keyingi safar qayta urinaman.")

    url = f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/releases/download/texnika-{slug}/{slug}.mp4"
    try:
        media = publish(Instagram(token), url, izoh, before=boshlandi, thumb_offset=1000)
    except ApiError as error:
        sys.exit(f"Instagram xatosi: {error}")
    print(f"Joylandi: {slug} {media}", flush=True)
    if not belgi(slug, f"joylandi {media} {kun}"):
        sys.exit(f"DIQQAT: video joylandi, lekin belgi qo'yilmadi: texnika-{slug}")


if __name__ == "__main__":
    main()
