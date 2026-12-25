#!/usr/bin/env python3
"""Navbatdagi manzaradan (manzaralar/ papkasi, keyin katalog) video yasaydi va Instagramga Reels qilib joylaydi.

Har bir rasm bir marta ishlatiladi. Holat GitHub Releases'da saqlanadi: izohi
"joylandi" yoki "yaroqsiz" deb boshlangan video joylanmaydi. GitHub Actions ichida ishlaydi (gh buyrug'i kerak).

  python3 joylash_agenti.py                 video yasab, Instagramga joylaydi
  python3 joylash_agenti.py --faqat-yasash  yasab, Releases'ga qo'yadi, Instagramga joylamaydi
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

from izohlar import izoh
from manzaralar import KATALOG, SUV, Unsuitable, download
from video_yarat import make

HERE = Path(__file__).resolve().parent
CAPTION = (HERE / "izoh.txt").read_text(encoding="utf-8").strip()
POLL = float(os.environ.get("POLL") or 20)
VERSION = "v5"  # ko'rinish o'zgarsa oshiriladi, shunda videolar qayta yasaladi
DONE, READY, SKIP = "joylandi", "tayyor", "yaroqsiz"


class ApiError(Exception):
    def __init__(self, status, info):
        self.status = status
        self.code = info.get("code")
        super().__init__(f"HTTP {status}, kod {self.code}: {info.get('message', 'noma’lum xato')}")


class Instagram:
    def __init__(self, token):
        self.token = token
        # IG... - Instagram orqali kirish tokeni, qolgani (EAA...) - Unified/Facebook login tokeni
        self.instagram_login = token.startswith("IG")
        host = "graph.instagram.com" if self.instagram_login else "graph.facebook.com"
        self.api = os.environ.get("IG_API") or f"https://{host}/v25.0"

    def account(self):
        """Tokenga ulangan Instagram akkauntining ID raqami."""
        if self.instagram_login:
            return self.call("GET", "me", {"fields": "user_id"})["user_id"]
        try:
            ids = [a["id"] for a in self.call("GET", "me/assigned_instagram_accounts", {"fields": "id"}).get("data", [])]
        except ApiError as error:
            if error.code not in (3, 10, 100, 200):
                raise
            ids = []
        if not ids:
            pages = self.call("GET", "me/accounts", {"fields": "instagram_business_account"}).get("data", [])
            ids = [p["instagram_business_account"]["id"] for p in pages if "instagram_business_account" in p]
        if len(set(ids)) != 1:
            sys.exit(f"Tokenga {len(set(ids))} ta Instagram akkaunt ulangan, bitta bo'lishi kerak. Hech narsa joylanmadi.")
        return ids[0]

    def call(self, method, path, params=None, body=None):
        url = path if path.startswith("http") else f"{self.api}/{path}"
        if params:
            url += "?" + urllib.parse.urlencode(params)
        request = urllib.request.Request(
            url,
            method=method,
            data=json.dumps(body).encode() if body is not None else None,
            headers={"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            try:
                info = json.load(error).get("error", {})
            except ValueError:
                info = {}
            raise ApiError(error.code, info) from None


def gh(*args, check=True):
    result = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and result.returncode:
        sys.exit(f"GitHub xatosi: {result.stderr.strip()}")
    return result


def tag_of(name):
    return "reel-" + re.sub(r"[^a-z0-9]+", "-", name.lower().replace("(unsplash)", "")).strip("-")[:60]


def file_of(tag):
    return f"{tag}-{VERSION}.mp4"


def has_video(state, tag):
    return bool(state) and any(a["name"] == file_of(tag) for a in state["assets"])


def release(tag):
    result = gh("release", "view", tag, "--json", "body,assets", check=False)
    if result.returncode:
        if "not found" in result.stderr.lower():
            return None
        sys.exit(f"GitHub xatosi: {result.stderr.strip()}")  # noaniq holatda joylamaymiz
    return json.loads(result.stdout)


def queue():
    """Avval sizning rasmlaringiz (manzaralar/), keyin katalog. (nom, teg, tayyorlovchi funksiya, izoh)"""
    items = []
    for path in sorted((HERE / "manzaralar").iterdir()):
        if path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
            items.append((path.stem, tag_of(path.stem), lambda output, folder, p=path: make(p, output), CAPTION))
    for name, focus, mood in KATALOG:
        def build(output, folder, name=name, focus=focus, mood=mood):
            make(download(name, folder), output, focus=focus, mood=mood, key=name, **SUV.get(name, {}))
        items.append((Path(name).stem, tag_of(Path(name).stem), build, izoh(name) or CAPTION))
    tags = [tag for _, tag, _, _ in items]
    if len(set(tags)) != len(tags) or "reel-" in tags:
        sys.exit("Rasm nomlari lotin harfi yoki raqamda va bir-biridan farqli bo'lsin.")
    return items


def contact_sheet(video, output):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", "fps=1/9,scale=360:-1,tile=6x1", "-frames:v", "1", "-q:v", "3", str(output)], check=True)


def prepare(title, tag, state, build):
    """Video hali yo'q bo'lsa yasab, Releases'ga qo'yadi."""
    name = file_of(tag)
    if has_video(state, tag):
        return name
    print(f"Video yasalyapti: {title}", flush=True)
    with tempfile.TemporaryDirectory() as folder:
        video, sheet = Path(folder) / name, Path(folder) / f"{tag}-{VERSION}.jpg"
        build(video, folder)
        contact_sheet(video, sheet)
        if state:
            gh("release", "upload", tag, str(video), str(sheet), "--clobber")
        else:
            gh("release", "create", tag, str(video), str(sheet), "--title", title, "--notes", READY)
    return name


def publish(ig, url, caption):
    user = ig.account()
    # is_ai_generated: Instagram'ning rasmiy "AI info" belgisi. Belgi qabul qilinmasa, video joylanmaydi.
    box = ig.call("POST", f"{user}/media", body={
        "media_type": "REELS", "video_url": url, "caption": caption, "is_ai_generated": True})["id"]
    for _ in range(45):
        time.sleep(POLL)
        status = ig.call("GET", box, {"fields": "status_code,status"})
        if status["status_code"] == "FINISHED":
            return ig.call("POST", f"{user}/media_publish", body={"creation_id": box})["id"]
        if status["status_code"] in ("ERROR", "EXPIRED"):
            sys.exit(f"Instagram videoni qabul qilmadi: {status.get('status')}")
    sys.exit("Instagram videoni 15 daqiqada tayyorlab ulgurmadi, keyingi safar qayta urinaman.")


def main():
    only_make = "--faqat-yasash" in sys.argv
    last_day = os.environ.get("OXIRGI_KUN") or "2027-01-14"
    if not only_make and date.today() > date.fromisoformat(last_day):
        print(f"{last_day} o'tdi: 2026 → 2027 videosi eskirgan, joylanmaydi.")
        return
    token = os.environ.get("IG_TOKEN", "").strip()
    if not only_make and not token:
        sys.exit("IG_TOKEN kiritilmagan.")
    left = int(os.environ.get("SONI") or 1) if only_make else 1
    for title, tag, build, caption in queue():
        state = release(tag)
        if state and (state["body"].startswith((DONE, SKIP)) or (only_make and has_video(state, tag))):
            continue
        try:
            name = prepare(title, tag, state, build)
        except Unsuitable as error:
            print(f"{title}: {error}, keyingisiga o'tdim.", flush=True)
            continue
        left -= 1
        if not only_make:
            break
        print(f"Tayyor, ko'rib chiqing: Releases → {title}", flush=True)
        if left <= 0:
            return
    else:
        print("Yangi manzara qolmadi. manzaralar/ papkasiga rasm qo'shing.")
        return
    url = f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/releases/download/{tag}/{name}"
    try:
        media = publish(Instagram(token), url, caption)
    except ApiError as error:
        sys.exit(f"Instagram xatosi: {error}")
    print(f"Joylandi: {media}", flush=True)
    for _ in range(3):  # belgi qo'yilmasa, video ikkinchi marta chiqib ketishi mumkin
        if gh("release", "edit", tag, "--notes", f"{DONE} {media}", check=False).returncode == 0:
            return
        time.sleep(5)
    sys.exit(f"DIQQAT: video joylandi, lekin belgi qo'yilmadi. Releases'dagi «{title}» izohiga {DONE} deb yozing.")


if __name__ == "__main__":
    main()
