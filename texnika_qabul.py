#!/usr/bin/env python3
"""Tayyor videoni havoladan oladi, tekshiradi va GitHub Releases'ga "tayyor" holatida qo'yadi. Muhit: SLUG, HAVOLA."""
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

from instagram import gh
from texnika_agenti import HERE, holat, navbat

slug, havola = os.environ["SLUG"], os.environ["HAVOLA"]
nom = next((v["nom"] for v in navbat() if v["slug"] == slug), None)
if not nom:
    sys.exit("Bunday slug navbat.json da yo'q.")
if not (HERE / "texnika" / slug / "izoh.txt").is_file():
    sys.exit(f"texnika/{slug}/izoh.txt yo'q.")
u = urlsplit(havola)
if u.scheme != "https" or not (u.hostname or "").endswith((".heygen.ai", ".heygen.com")):
    sys.exit(f"Havola HeyGen'niki emas: {u.hostname}")
h = holat(slug)
if h and h.startswith("joyl"):
    sys.exit(f"Bu video allaqachon joylangan: {h}")
fayl = Path(f"{slug}.mp4")
with urllib.request.urlopen(urllib.request.Request(havola, headers={"User-Agent": "Mozilla/5.0"}), timeout=120) as r:
    fayl.write_bytes(r.read(200_000_000))
d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(fayl)], capture_output=True, text=True, check=True).stdout)
v = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
uzun = float(d["format"]["duration"])
if (v.get("width"), v.get("height")) != (1080, 1920) or not any(s["codec_type"] == "audio" for s in d["streams"]) or not 20 <= uzun <= 180:
    sys.exit(f"Video mos emas: {v.get('width')}x{v.get('height')}, {uzun:.0f} soniya")
if h is None:
    gh("release", "create", f"texnika-{slug}", str(fayl), "--title", f"Texnika: {nom}", "--notes", "tayyor")
else:
    gh("release", "upload", f"texnika-{slug}", str(fayl), "--clobber")
    gh("release", "edit", f"texnika-{slug}", "--notes", "tayyor")
print(f"Navbatda: {nom}, {uzun:.0f} soniya, {fayl.stat().st_size / 1e6:.1f} MB")
