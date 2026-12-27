"""Kompaniya nomidan sohani, belgi va ranglarni tanlaydi. Rasmini logo3d.py chizadi."""
import json, re, zlib
from pathlib import Path
from PIL import ImageFont
BU = Path(__file__).resolve().parent
BELGI = json.loads((BU / "shrift/belgilar.json").read_text())
MONT = str(BU / "shrift/Montserrat.ttf")

# soha: (tugma yozuvi, belgilar, ranglar, so'z boshlari, aynan mos so'zlar)
SOHA = {
 "kafe": ("☕ Kafe, restoran", ["mug-hot", "utensils", "bowl-food"], ["#8A3B12", "#B3261E", "#2F5D3A"],
   "kafe cafe coffee kofe qahva restoran restaurant oshxona choyxona pizza pitsa burger lavash kabob kebab shashlik milliy-taom food taom somsa grill donar", "osh bar fud"),
 "shirin": ("🍰 Shirinlik, non", ["cake-candles", "bread-slice", "cookie"], ["#B4456B", "#9A4F16", "#6B3FA0"],
   "tort shirin konditer bakery pekarn novvoy pishiriq dessert desert muzqaymoq", "non cake sweet"),
 "mehmon": ("🏨 Mehmonxona", ["hotel", "key", "bed"], ["#1F3F77", "#7A5A12", "#5B2A6E"],
   "mehmonxona hotel otel hostel guest gostin boutique resort sanatori dam-olish motel", "inn"),
 "sayohat": ("✈️ Sayohat", ["plane", "compass", "mountain-sun"], ["#0B6E8F", "#C2410C", "#1E6B4B"],
   "travel sayohat turizm tourism turfirma voyage avia trip sayyoh ekskurs", "tur tour tours turs turlar"),
 "savdo": ("🛍 Doʻkon, savdo", ["bag-shopping", "store", "cart-shopping"], ["#0F766E", "#B42318", "#3538A6"],
   "savdo market magazin do'kon dokon supermarket shop store bozor minimarket trade", "mart"),
 "kiyim": ("👗 Kiyim, moda", ["shirt", "gem", "star"], ["#3B2A5E", "#A11D5B", "#1F2937"],
   "kiyim moda fashion atelye butik boutik libos textil tekstil poyabzal odejda brend", "wear style"),
 "gozal": ("💅 Goʻzallik saloni", ["spa", "scissors", "gem"], ["#A8326B", "#6D3B9E", "#8C5A2B"],
   "go'zal gozal beauty salon barber sartarosh kosmet manikyur nail parfum", "spa"),
 "tibbiyot": ("🩺 Klinika, dorixona", ["heart-pulse", "stethoscope", "pills"], ["#0E7490", "#15803D", "#1D4ED8"],
   "klinik clinic shifo medik medit medical dorixona apteka hospital doctor doktor stomatolog dent tibb", "med"),
 "talim": ("🎓 Oʻquv markaz", ["graduation-cap", "book", "pencil"], ["#1D4ED8", "#B45309", "#166534"],
   "o'quv oquv ta'lim talim maktab school academy akadem kurs education edu universit litsey bogcha bog'cha study", ""),
 "avto": ("🚗 Avto", ["car-side", "gears", "wrench"], ["#B91C1C", "#1F2937", "#1E4E8C"],
   "avto auto moto servis mashina shina taksi taxi rent-car", "car cars"),
 "qurilish": ("🏗 Qurilish, uy", ["building", "house", "helmet-safety"], ["#B45309", "#334155", "#14532D"],
   "qurilish stroy build uy-joy kvartir remont ta'mir tamir mebel estate house arxitekt", "uy dom home"),
 "agro": ("🌱 Agro, tabiat", ["seedling", "wheat-awn", "leaf"], ["#2E7D32", "#4D7C0F", "#8A6A12"],
   "agro ferm bog'dor gul flower eko eco organik paxta chorva", "bog bog' don"),
 "texno": ("💻 Texnika, IT", ["laptop", "mobile-screen", "code"], ["#3730A3", "#0369A1", "#0F172A"],
   "texno techno tech soft digital kompyuter computer telefon mobile elektron", "it"),
 "sport": ("🏋️ Sport", ["dumbbell", "trophy", "futbol"], ["#C2410C", "#1E3A8A", "#111827"],
   "sport fitnes fitness gym futbol football arena", ""),
 "boshqa": ("✨ Boshqa", ["star", "snowflake", "handshake"], ["#1F3F77", "#B21826", "#166534"], "", ""),
}

# Logotip harflarining 21 xil kelishi; tartibi logo3d.py dagi YOL bilan bir xil. Uchlikdagi 1-variant tepadan, 2-si uzoqdan, 3-si yondan; birinchi uchlikda 3-si yerni qo'porib chiqadi.
KIRISH = [
 ["og‘ib tushadi", "o‘z o‘qida buralib tushadi", "ag‘darilib tushadi", "g‘ildirab tushadi", "qor uchqunidek suzib tushadi", "burama bo‘lib tushadi", "to‘pdek sakrab tushadi"],
 ["uzoqdan aylanib keladi", "uzoqdan yoy bo‘ylab keladi", "girdobdan aylanib chiqadi", "kamera ustidan uchib o‘tib qo‘nadi", "uzoqdan ilon izi bo‘lib keladi", "uzoqdagi bir nuqtadan sochilib keladi", "uzoqdan sakrab-sakrab keladi"],
 ["yon tomondan g‘ildirab keladi", "yon tomondan buralib keladi", "yuqori burchaklardan uchib keladi", "davra bo‘ylab aylanib keladi", "yotgan holda sirg‘alib kelib, turib oladi", "yon tomondan sakrab keladi", "yerni qo‘porib chiqadi"]]
VARIANT = 63  # "Boshqa variantlar" 6 marta bosilsa, 21 xilning hammasi ko'rinadi
def kirish(nom, n):
    """n-variantda harflar qaysi usulda kelishi, 0..20."""
    g, b, u = n % 3, n // 3, zlib.crc32(soda(nom).encode()) // 5; k = len(KIRISH[g])
    i = (u + b) % k if g < 2 else k - 1 if b % k == 0 else (u + b % k) % (k - 1)  # birinchi uchlikning 3-varianti doim yerni qo'porib chiqadi
    return sum(len(a) for a in KIRISH[:g]) + i
def guruh(k): return 0 if k < len(KIRISH[0]) else 1 if k < len(KIRISH[0]) + len(KIRISH[1]) else 2
def kirish_nomi(nom, n): return sum(KIRISH, [])[kirish(nom, n)]

def soda(s): return re.sub(r"[ʻʼ‘’`´]", "'", s.lower())
def soha_top(nom):
    """Nomdan sohani topadi, topilmasa None. Avval aynan mos so'zlar, keyin so'z boshlari."""
    soz = re.findall(r"[\w']+", soda(nom))
    for k, v in SOHA.items():
        if set(soz) & set(v[4].split()): return k
    for k, v in SOHA.items():
        if any(w.startswith(b) for w in soz for b in v[3].split() if "-" not in b): return k
    return None

def harflar(nom, soha):
    """Bosh harflar; 'kafe', 'hotel' kabi umumiy so'zlar hisobga olinmaydi."""
    soz = re.findall(r"[\w'ʻʼ‘’]+", nom)
    asosiy = [w for w in soz if soha_top(w) is None] or soz
    if len(asosiy) == 1:  # o'zbekcha qo'sh harflar: Sh, Ch, Oʻ, Gʻ
        m = re.match(r"(?i)sh|ch|[og]['ʻʼ‘’]", asosiy[0])
        if m: return m[0][0].upper() + re.sub(r"['ʼ‘’]", "ʻ", m[0][1])
    return "".join(w[0] for w in asosiy[:2]).upper() or "K"

def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def yozuv(d, matn, x, y, o, rang):
    f = ImageFont.truetype(MONT, 100); f.set_variation_by_axes([800]); l, t, r, p = f.getbbox(matn)
    f = ImageFont.truetype(MONT, int(100 * min(o / (r - l), o * .8 / (p - t)))); f.set_variation_by_axes([800]); l, t, r, p = f.getbbox(matn)
    d.text((x - (l + r) / 2, y - (t + p) / 2), matn, font=f, fill=rang)
