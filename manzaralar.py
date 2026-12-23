"""Agent foydalanadigan manzaralar. Wikimedia Commons'dan olinadi, faqat CC0 yoki public domain.
(fayl nomi, kesish markazi chapdan 0..1, musiqa kayfiyati)"""
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

AGENT = {"User-Agent": "qorbobo-reels/1.0 (https://github.com; shaxsiy loyiha)"}
KATALOG = [
    ("Moraine Lake (Unsplash xr5whzQaers).jpg", 0.55, "hayrat"),
    ("Basted Lane near Sevenoaks.jpg", 0.55, "bayram"),
    ("Picturesque mountain valley (Unsplash).jpg", 0.55, "hayrat"),
    ("Zelenci 2014 (2).jpg", 0.55, "sokin"),
    ("Creek in the dark forest (Unsplash).jpg", 0.55, "sehrli"),
    ("Peaceful Austrian valley (Unsplash).jpg", 0.60, "bayram"),
    ("Canada (Unsplash RxFjv7M5ouw).jpg", 0.45, "hayrat"),
    ("Peaceful island on a lake (Unsplash).jpg", 0.70, "sokin"),
    ("Mountain lake (Unsplash).jpg", 0.58, "hayrat"),
    ("Coastal green mountains valley (Unsplash).jpg", 0.45, "sehrli"),
    ("Lake in a mountain valley (Unsplash).jpg", 0.35, "sokin"),
    ("Hike in the green mountains (Unsplash).jpg", 0.50, "hayrat"),
    ("Mountain reflection in a lake (Unsplash).jpg", 0.50, "sokin"),
    ("Serene green mountains (Unsplash).jpg", 0.35, "sehrli"),
    ("Moraine Lake by surrounded by trees and mountains (Unsplash).jpg", 0.50, "hayrat"),
]


class Unsuitable(Exception):
    """Rasm yaroqsiz: agent keyingisiga o'tadi."""


def fetch(url, timeout=120):
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=timeout) as response:
        return response.read()


def download(name, folder):
    """Litsenziya va o'lchamni tekshirib, asl fayldan 3840 piksellik nusxani yuklaydi."""
    query = urllib.parse.urlencode({
        "action": "query", "format": "json", "titles": "File:" + name, "prop": "imageinfo",
        "iiprop": "url|size|extmetadata", "iiextmetadatafilter": "LicenseShortName|Copyrighted", "iiurlwidth": 3840,
    })
    page = next(iter(json.loads(fetch("https://commons.wikimedia.org/w/api.php?" + query))["query"]["pages"].values()))
    if "imageinfo" not in page:
        raise Unsuitable("fayl topilmadi")
    info = page["imageinfo"][0]
    licence = info["extmetadata"].get("LicenseShortName", {}).get("value", "")
    if not re.match(r"(CC0|Public domain|PDM)", licence, re.IGNORECASE):
        raise Unsuitable(f"litsenziyasi mos emas: {licence or 'nomaʼlum'}")
    if info["width"] < 1080 or info["height"] < 1600:
        raise Unsuitable(f"o'lchami kichik: {info['width']}x{info['height']}")
    path = Path(folder) / ("manzara" + Path(name).suffix.lower())
    smaller = info["width"] > 3840 and info["height"] * 3840 / info["width"] >= 1600
    path.write_bytes(fetch(info["thumburl"] if smaller else info["url"]))
    return path
