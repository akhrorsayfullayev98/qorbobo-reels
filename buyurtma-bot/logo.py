"""Kompaniya nomi va sohasiga mos original logotip chizadi. Bir xil nom va raqam doim bir xil logotip beradi."""
import json, math, re, zlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
BU = Path(__file__).resolve().parent
BELGI = json.loads((BU / "shrift/belgilar.json").read_text())
MONT, FA = str(BU / "shrift/Montserrat.ttf"), str(BU / "shrift/fa-solid-900.ttf")
S = 4  # silliq chekka uchun kattalashtirib chiziladi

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
def toq(c, k=.62): return tuple(int(v * k) for v in c)
def och(c, k=.86): return tuple(int(v + (255 - v) * k) for v in c)
def kopburchak(n, r, c, bur): return [(c + r * math.cos(bur + 2 * math.pi * i / n), c + r * math.sin(bur + 2 * math.pi * i / n)) for i in range(n)]

def ikon(d, nom, x, y, o, rang):
    b = chr(BELGI[nom]); f = ImageFont.truetype(FA, 100); l, t, r, p = f.getbbox(b)
    f = ImageFont.truetype(FA, int(100 * o / max(r - l, p - t))); l, t, r, p = f.getbbox(b)
    d.text((x - (l + r) / 2, y - (t + p) / 2), b, font=f, fill=rang)

def yozuv(d, matn, x, y, o, rang):
    f = ImageFont.truetype(MONT, 100); f.set_variation_by_axes([800]); l, t, r, p = f.getbbox(matn)
    f = ImageFont.truetype(MONT, int(100 * min(o / (r - l), o * .8 / (p - t)))); f.set_variation_by_axes([800]); l, t, r, p = f.getbbox(matn)
    d.text((x - (l + r) / 2, y - (t + p) / 2), matn, font=f, fill=rang)

def chiz(nom, soha, n):
    """n-variant, 512x512 shaffof rasm."""
    _, belgilar, ranglar, *_ = SOHA.get(soha) or SOHA["boshqa"]
    u = zlib.crc32(soda(nom).encode()); R = 512 * S; c = R / 2; oq = (255, 255, 255)
    shakl, davr = n % 3, n // 3
    rang = rgb(ranglar[(u + n + davr) % 3]); b = belgilar[(n + davr) % 3]
    im = Image.new("RGBA", (R, R)); d = ImageDraw.Draw(im)
    if shakl == 0:      # to'la doira, ichida oq halqa va belgi
        r = 250 * S; d.ellipse((c - r, c - r, c + r, c + r), fill=rang)
        r = 222 * S; d.ellipse((c - r, c - r, c + r, c + r), outline=oq, width=7 * S); ikon(d, b, c, c, 250 * S, oq)
    elif shakl == 1:    # bosh harflar halqada, pastda kichik belgi
        r = 236 * S; d.ellipse((c - r, c - r, c + r, c + r), fill=och(rang), outline=rang, width=22 * S)
        yozuv(d, harflar(nom, soha), c, c - 30 * S, 250 * S, toq(rang))
        q, y = 74 * S, c + 176 * S; d.ellipse((c - q, y - q, c + q, y + q), fill=rang, outline=oq, width=10 * S); ikon(d, b, c, y, 78 * S, oq)
    else:               # burchagi yumaloq olti/sakkiz qirrali nishon
        k = 6 if davr % 2 == 0 else 8; p = kopburchak(k, 214 * S, c, math.pi / k if k == 8 else math.pi / 2)
        d.polygon(p, fill=toq(rang, .8)); d.line(p + p[:2], fill=toq(rang, .8), width=64 * S, joint="curve")
        for x, y in p: d.ellipse((x - 32 * S, y - 32 * S, x + 32 * S, y + 32 * S), fill=toq(rang, .8))
        p = kopburchak(k, 196 * S, c, math.pi / k if k == 8 else math.pi / 2); d.line(p + p[:2], fill=och(rang, .6), width=8 * S, joint="curve")
        ikon(d, b, c, c, 220 * S, oq)
    return im.resize((512, 512), Image.LANCZOS)

def tanlov(nom, soha, bosh, yol):
    """Uchta variantni raqamlab bitta rasmga joylaydi."""
    im = Image.new("RGB", (1080, 470), (247, 249, 252)); d = ImageDraw.Draw(im)
    for i in range(3):
        x = 30 + i * 350; d.rounded_rectangle((x, 30, x + 320, 440), 28, fill="white", outline=(222, 228, 236), width=2)
        l = chiz(nom, soha, bosh + i).resize((250, 250), Image.LANCZOS); im.paste(l, (x + 35, 60), l)
        d.ellipse((x + 132, 346, x + 188, 402), fill=(20, 44, 84)); yozuv(d, str(i + 1), x + 160, 374, 26, "white")
    im.save(yol)
