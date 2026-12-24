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
    ("Picturesque mountain valley (Unsplash).jpg", 0.55, "hayrat"),
    ("Zelenci 2014 (2).jpg", 0.55, "sokin"),
    ("Peaceful Austrian valley (Unsplash).jpg", 0.60, "bayram"),
    ("Mountain lake (Unsplash).jpg", 0.58, "hayrat"),
    ("Coastal green mountains valley (Unsplash).jpg", 0.45, "sehrli"),
    ("Lake in a mountain valley (Unsplash).jpg", 0.35, "sokin"),
    ("Mountain reflection in a lake (Unsplash).jpg", 0.50, "sokin"),
    ("Serene green mountains (Unsplash).jpg", 0.35, "sehrli"),
]

# Suv chegarasi va suvdan chiqib turgan toshlar: 1080x1600 ga kesilgan rasmdagi nuqtalar.
SUV = {
    'Moraine Lake (Unsplash xr5whzQaers).jpg': dict(
        water=[[(0, 1074), (200, 1078), (330, 1088), (480, 1090), (640, 1096), (800, 1096), (900, 1100), (1080, 1104), (1080, 1415), (1000, 1440), (985, 1480), (900, 1480), (840, 1478), (800, 1520), (735, 1530), (730, 1600), (0, 1600)]],
        dry=[[(118, 1378), (170, 1366), (232, 1368), (235, 1390), (160, 1402), (118, 1396)], [(352, 1390), (385, 1360), (425, 1340), (470, 1375), (476, 1393), (420, 1402), (360, 1400)], [(978, 1118), (1080, 1124), (1080, 1164), (1030, 1162), (985, 1150)], [(1000, 1318), (1035, 1311), (1066, 1322), (1066, 1331), (1000, 1332)], [(612, 1448), (630, 1439), (651, 1452), (645, 1463), (618, 1463)]],
    ),
    'Zelenci 2014 (2).jpg': dict(
        water=[[(0, 1082), (120, 1082), (215, 1072), (330, 1062), (470, 1053), (700, 1056), (850, 1060), (985, 1060), (1003, 1085), (1000, 1118), (968, 1112), (918, 1140), (918, 1160), (945, 1190), (895, 1200), (845, 1225), (800, 1245), (765, 1270), (745, 1290), (752, 1335), (735, 1352), (690, 1348), (680, 1336), (615, 1418), (570, 1412), (540, 1390), (470, 1385), (440, 1402), (320, 1402), (210, 1412), (120, 1418), (0, 1440)]],
        dry=[],
    ),
    'Mountain lake (Unsplash).jpg': dict(
        water=[[(0, 827), (300, 828), (450, 834), (700, 833), (1080, 832), (1080, 1600), (0, 1600)]],
        dry=[],
    ),
    'Coastal green mountains valley (Unsplash).jpg': dict(
        water=[[(0, 1440), (110, 1424), (250, 1395), (340, 1362), (420, 1305), (510, 1268), (620, 1252), (800, 1246), (950, 1242), (1080, 1243), (1080, 1600), (0, 1600)]],
        dry=[],
    ),
    'Lake in a mountain valley (Unsplash).jpg': dict(
        water=[[(0, 1236), (120, 1212), (240, 1200), (330, 1185), (365, 1160), (480, 1166), (640, 1180), (780, 1185), (900, 1188), (1080, 1190), (1080, 1600), (0, 1600)]],
        dry=[[(890, 1212), (1080, 1206), (1080, 1234), (1000, 1226)]],
    ),
    'Mountain reflection in a lake (Unsplash).jpg': dict(
        water=[[(0, 893), (300, 895), (600, 893), (800, 890), (1080, 888), (1080, 1600), (0, 1600)]],
        dry=[],
    ),
}

# Qor qalinligi (snow) va yog'och/tom rangi saqlanishi (wood); yozilmagani: snow=0.4, wood=0
QOR = {
    "Lake in a mountain valley (Unsplash).jpg": dict(snow=0.85),
    "Serene green mountains (Unsplash).jpg": dict(
        snow=0.75, heaven=[[(700, 230), (1080, 180), (1080, 592), (985, 596), (930, 602), (880, 630), (820, 592), (760, 560), (715, 540), (700, 535)]]),
    "Coastal green mountains valley (Unsplash).jpg": dict(snow=0.65),
    "Zelenci 2014 (2).jpg": dict(snow=0.55),
    "Peaceful Austrian valley (Unsplash).jpg": dict(snow=0.45, wood=0.8),
}
for _nom, _qiymat in QOR.items():
    SUV.setdefault(_nom, {}).update(_qiymat)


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
