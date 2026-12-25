#!/usr/bin/env python3
"""Instagram statistikasini o'qiydi: obunachilar soni, davlatlar ulushi va 30 kunlik ko'rishlar.

Faqat o'qiydi, hech narsa joylamaydi. Repozitoriy ochiq bo'lsa, natija Actions jurnalida hammaga ko'rinadi,
shuning uchun akkaunt nomi, ID va token chiqarilmaydi.
"""
import os
import re
import sys
import time

from joylash_agenti import ApiError, Instagram


def ask(ig, user, **params):
    """So'rov natijasi yoki None (xato sababi jurnalga yoziladi)."""
    try:
        data = ig.call("GET", f"{user}/insights", params).get("data", [])
    except ApiError as error:
        print(f"  olinmadi ({params['metric']}): HTTP {error.status}, kod {error.code}")
        if error.code in (10, 200):
            print("  sabab: tokenda statistika ruxsati (manage_insights) yo'q")
        return None
    return data[0].get("total_value", {}) if data else None


def rows(total):
    parts = (total or {}).get("breakdowns") or [{}]
    return sorted(((r["dimension_values"][-1], r["value"]) for r in parts[0].get("results", [])), key=lambda r: -r[1])


def main():
    token = os.environ.get("IG_TOKEN", "").strip()
    if not token:
        sys.exit("IG_TOKEN kiritilmagan.")
    ig = Instagram(token)
    if not ig.instagram_login:
        try:
            given = {p["permission"] for p in ig.call("GET", "me/permissions").get("data", []) if p["status"] == "granted"}
            for need in ("instagram_basic", "instagram_content_publish", "instagram_manage_insights", "pages_read_engagement"):
                print(f"Ruxsat {need}: {'bor' if need in given else 'YO‘Q'}")
        except ApiError as error:
            print(f"Ruxsatlar o'qilmadi: HTTP {error.status}, kod {error.code}")
    try:
        user = ig.account()
    except ApiError as error:
        sys.exit("Akkaunt topilmadi: " + re.sub(r"\d{5,}", "***", str(error)))
    try:
        info = ig.call("GET", user if not ig.instagram_login else "me", {"fields": "followers_count"})
        print(f"Obunachilar: {info.get('followers_count')}")
    except ApiError as error:
        print(f"Obunachilar soni o'qilmadi: HTTP {error.status}, kod {error.code}")

    print("Davlatlar (obunachilar):")
    found = rows(ask(ig, user, metric="follower_demographics", period="lifetime", metric_type="total_value",
                     timeframe="this_month", breakdown="country"))
    whole = sum(value for _, value in found)
    for name, value in found[:10]:
        print(f"  {name}: {100 * value / whole:.1f}%")

    now = int(time.time())
    total = ask(ig, user, metric="views", period="day", metric_type="total_value", since=now - 30 * 86400 + 60, until=now)
    if total is not None:
        print(f"Oxirgi 30 kundagi ko'rishlar: {total.get('value')}")


if __name__ == "__main__":
    main()
