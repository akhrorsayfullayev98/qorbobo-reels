"""Haqiqiy 3D logotip: emblema va kompaniya nomi (oltin, xrom, marmar, yog'och, shisha, neon) ikki tomonlama jism
bo'lib quriladi, logo3d.c uni har tomondan yorug'lik, aks va soya bilan chizadi. Animatsiyada logotip tepadan
tushadi, oldi, yoni, orqasi va ustini ko'rsatib aylanadi. Bir xil nom va raqam doim bir xil natija beradi."""
import ctypes, gc, math, os, subprocess, sys, tempfile, zlib
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import logo as asos
SH = Path(__file__).resolve().parent / "shrift"
EN, BO = 900, 500           # logotip maydoni, birlik
F32 = np.float32
VARIANT = 18

# ---------- materiallar ----------
def rampa(*nuq):
    """0..1 yorug'likdan rangga o'tish jadvali."""
    x = [n[0] for n in nuq]; return np.stack([np.interp(np.linspace(0, 1, 512), x, [n[1][i] for n in nuq]) for i in range(3)], 1).astype(F32)
METALL = {
 "oltin": rampa((0, (48, 24, 4)), (.28, (134, 82, 18)), (.55, (212, 154, 48)), (.78, (250, 212, 116)), (1, (255, 249, 222))),
 "xrom": rampa((0, (22, 26, 34)), (.28, (92, 100, 114)), (.55, (168, 177, 190)), (.8, (226, 232, 240)), (1, (255, 255, 255))),
 "pushti": rampa((0, (62, 24, 18)), (.28, (142, 76, 58)), (.55, (206, 138, 112)), (.78, (244, 196, 172)), (1, (255, 244, 236))),
 "mis": rampa((0, (46, 14, 4)), (.28, (136, 58, 20)), (.55, (206, 106, 48)), (.78, (246, 170, 108)), (1, (255, 238, 214))),
 "jez": rampa((0, (52, 32, 6)), (.28, (138, 98, 28)), (.55, (214, 170, 72)), (.78, (246, 218, 138)), (1, (255, 250, 220))),
}

def shovqin(h, w, k, u):
    r = np.random.default_rng(u); s = np.zeros((h, w), F32); a = 1.
    for i in range(5):
        q = r.random((max(2, int(h / k * 2 ** i)) + 2, max(2, int(w / k * 2 ** i)) + 2)).astype(F32); s += a * cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC); a *= .5
    return (s - s.min()) / (s.max() - s.min())

def marmar(h, w, u, K):
    y, x = np.mgrid[0:h, 0:w].astype(F32) * (2 / K); n = shovqin(h, w, 165 * K, u); n2 = shovqin(h, w, 60 * K, u + 1)
    t = 1 - np.clip(abs(np.sin((x * .7 + y * 1.6) / 190 + n * 9 + n2 * 1.6)) * 3.4, 0, 1); t = cv2.GaussianBlur(t, (0, 0), 1.3) * np.clip(n2 * 1.8 - .4, 0, 1)
    return np.array([246, 244, 241], F32) - (t[..., None] * np.array([108, 104, 98], F32)) - ((1 - n)[..., None] * 24)
def yogoch(h, w, u, K):
    y, x = np.mgrid[0:h, 0:w].astype(F32) * (2 / K); n = shovqin(h, w, 260 * K, u); t = np.random.default_rng(u).random((h, 24)).astype(F32)
    tola = cv2.GaussianBlur(cv2.resize(t, (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), .8)
    d = .5 + .5 * np.sin(y / 9.5 + n * 26 + np.sin(x / 420) * 2); q = np.clip(.62 * d + .38 * tola, 0, 1)[..., None]
    return np.array([66, 34, 17], F32) * (1 - q) + np.array([142, 84, 44], F32) * q
def taralgan(h, w, u, rang):
    t = np.random.default_rng(u).random((h, w)).astype(F32); t = cv2.blur(t, (241, 1)); t = (t - t.mean()) / t.std()
    return np.clip(np.array(rang, F32) * (1 + .13 * t[..., None]), 0, 255)

# ---------- geometriya ----------
def shakl(chiz, h, w):
    im = Image.new("L", (w, h)); chiz(ImageDraw.Draw(im)); return np.asarray(im, F32) / 255

def ichki(m):
    """Niqob ichida chetgacha masofa, piksel."""
    return cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)

def bort(m, r, bal, tur="yumaloq"):
    """Qirrasi r kenglikda silliqlangan, balandligi bal bo'lgan bo'rtma."""
    t = np.clip(ichki(m) / r, 0, 1); return (np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) if tur == "yumaloq" else t) * bal

# ---------- yozuv ----------
def bor(f, matn):
    yoq = f.getmask("\uffff").getbbox(), bytes(f.getmask("\uffff"))
    return all(c.isspace() or (f.getmask(c).getbbox(), bytes(f.getmask(c))) != yoq for c in matn)
def shrift(nomlar, matn, o):
    for n in nomlar:
        f = ImageFont.truetype(str(SH / "3d" / n), 60)
        if bor(f, matn): return str(SH / "3d" / n)
    return str(SH / "3d/FiraSans-Black.ttf")
def qatorla(matn, yol, w, h):
    """Eng katta sig'adigan bir yoki ikki qatorli joylashuv."""
    s = matn.split(); eng = None
    for q in [[matn]] + [[" ".join(s[:i]), " ".join(s[i:])] for i in range(1, len(s))]:
        f = ImageFont.truetype(yol, 200); en = max(f.getbbox(x)[2] - f.getbbox(x)[0] for x in q)
        l, t, r, b = f.getbbox("HÇgy" if any(c in "gjpqy" for c in matn) else "H"); bo = (b - t) * (1 if len(q) == 1 else 2.52)
        o = min(200 * w / en, 200 * h * (.62 if len(q) == 1 else .72) / bo)
        k = o / (1.12 if len(q) > 1 else 1), -en  # teng bo'lsa, qatorlari baravarrog'i
        if eng is None or k > eng[0]: eng = (k, o, q)
    return int(eng[1]), eng[2]
def yoz(d, qat, yol, o, cx, cy):
    f = ImageFont.truetype(yol, o); l, t, r, b = f.getbbox("H"); bal = b - t; qad = bal * 1.52
    for i, q in enumerate(qat):
        L, _, R, _ = f.getbbox(q); d.text((cx - (L + R) / 2, cy - (t + b) / 2 + (i - (len(qat) - 1) / 2) * qad), q, font=f, fill=255)

# ---------- uslublar ----------
# lavha shakli, lavha yuzasi, hoshiya, harf materiali, medalyon, shriftlar, KATTA harf
KR = ["ArsenalSC-Regular.ttf", "Tektur-Medium.ttf", "Lora-BoldItalic.ttf", "FiraSans-Black.ttf"]
USLUB = [
 dict(nom="Oltin va koʻk sir", em="doira", lav="kapsula", yuza=("sir", (12, 34, 88)), hosh="oltin", harf="oltin", med=("sir", (12, 34, 88)), sh=["Gloock-Regular.ttf", "Lora-BoldItalic.ttf"]),
 dict(nom="Xrom va qizil", em="olti", lav="qiya", yuza=("sir", (150, 10, 22)), hosh="xrom", harf="xrom", med=("taroq", (44, 48, 56)), sh=["BigShoulders-Bold.ttf", "Tektur-Medium.ttf"], kat=1),
 dict(nom="Marmar va pushti oltin", em="qalqon", lav="tort", yuza=("marmar",), hosh="pushti", harf="pushti", med=("marmar",), sh=["YoungSerif-Regular.ttf", "Lora-BoldItalic.ttf"]),
 dict(nom="Zumrad va oltin", em="doira", lav="tort", yuza=("sir", (4, 74, 54)), hosh="oltin", harf="oltin", med=("metall", "oltin"), sh=["ArsenalSC-Regular.ttf"]),
 dict(nom="Yongʻoq yogʻochi va jez", em="kvadrat", lav="tort", yuza=("yogoch",), hosh="jez", harf="jez", med=("yogoch",), sh=["EricaOne-Regular.ttf", "FiraSans-Black.ttf"]),
 dict(nom="Rangli shisha", em="kvadrat", lav="bayroq", yuza=("sir", (238, 243, 250)), hosh="xrom", harf="*", med=("*",), sh=["Outfit-Bold.ttf", "FiraSans-Black.ttf"]),
 dict(nom="Qora poʻlat va mis", em="olti", lav="qirqma", yuza=("taroq", (38, 40, 46)), hosh="mis", harf="mis", med=("taroq", (30, 31, 36)), sh=["Boldonse-Regular.ttf", "Tektur-Medium.ttf"], kat=1),
 dict(nom="Oq keramika", em="doira", lav="tort", yuza=("sir", (244, 242, 238)), hosh="*", harf="*", med=("*",), sh=["WorkSans-BoldItalic.ttf", "Lora-BoldItalic.ttf"]),
 dict(nom="Neon", em="kvadrat", lav="tort", yuza=("taroq", (22, 25, 36)), hosh="xrom", harf="neon", med=("taroq", (14, 16, 26)), sh=["Tektur-Medium.ttf"]),
]
NEON = [(40, 220, 255), (255, 70, 170), (90, 255, 150), (255, 176, 40)]

def lavha_chiz(tur, x, y, w, h, i, K):
    """Chap va o'ng tomoni bir xil shakl: orqasidan ham shunday ko'rinadi."""
    x, y, X, Y = x + i, y + i, x + w - i, y + h - i
    if tur == "qirqma": c = 44 * K - i * .6; p = [(x + c, y), (X - c, y), (X, y + c), (X, Y - c), (X - c, Y), (x + c, Y), (x, Y - c), (x, y + c)]
    elif tur == "qiya": q = 46 * K; p = [(x + i * .3, y), (X - i * .3, y), (X - q, Y), (x + q, Y)]
    elif tur == "bayroq": q = 50 * K; p = [(x + q, y), (X - q, y), (X - i * .2, (y + Y) / 2), (X - q, Y), (x + q, Y), (x + i * .2, (y + Y) / 2)]
    else: r = (Y - y) / 2 if tur == "kapsula" else 34 * K - i * .5; return lambda d: d.rounded_rectangle((x, y, X, Y), r, fill=255)
    return lambda d: d.polygon(p, fill=255)

def emblema_shakl(tur, x, y, r):
    if tur == "doira": return lambda d: d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    if tur == "kvadrat": q = r * .93; return lambda d: d.rounded_rectangle((x - q, y - q, x + q, y + q), r * .34, fill=255)
    if tur == "olti":
        p = [(x + r * 1.06 * math.sin(math.pi / 3 * i), y - r * 1.06 * math.cos(math.pi / 3 * i)) for i in range(6)]; return lambda d: d.polygon(p, fill=255)
    p = [(x - r * .86, y - r * .84), (x, y - r * 1.02), (x + r * .86, y - r * .84)]  # qalqon
    p += [(x + r * .86 * math.cos(t) ** .75, y + r * (.08 + .96 * math.sin(t))) for t in np.linspace(0, math.pi / 2, 24)]
    p += [(x - r * .86 * math.cos(t) ** .75, y + r * (.08 + .96 * math.sin(t))) for t in np.linspace(math.pi / 2, 0, 24)]; return lambda d: d.polygon(p, fill=255)

# ---------- jism ----------
C = ctypes.CDLL(os.environ.get("LOGO3D_SO") or str(Path(__file__).resolve().parent / "chizuvchi.so"))
C.jism_och.restype = ctypes.c_void_p
RAMPA = {n: i for i, n in enumerate(METALL)}

class Jism:
    """Bitta logotipning 3D jismi. K: bir birlikka to'g'ri keladigan piksel (aniqlik)."""
    def __init__(self, nom, soha, n, K=1.):
        u = zlib.crc32(asos.soda(nom).encode()); s = USLUB[(u + n) % len(USLUB)]; davr = n // len(USLUB)
        _, belgilar, ranglar, *_ = asos.SOHA.get(soha) or asos.SOHA["boshqa"]
        ozi = tuple(min(255, int(v * 1.25 + 12)) for v in asos.rgb(ranglar[(u + n) % 3])); belgi = chr(asos.BELGI[belgilar[(u // 7 + n) % 3]]); harfli = (u // 3 + n + davr) % 4 == 3
        neon = NEON[(u + n + davr) % 4]; h, w = int(BO * K), int(EN * K)
        matn = nom.replace("ʻ", "‘").replace("'", "‘").replace("`", "‘").replace("ʼ", "’")
        if s.get("kat"): matn = matn.upper()
        shr = s["sh"] if davr == 0 or any("А" <= c <= "ӿ" for c in matn) else [USLUB[(u + n + 4) % len(USLUB)]["sh"][0]]
        yol = shrift(shr + s["sh"] + KR, matn, 60)
        def tekst(t):
            if t[0] == "*": return np.array(ozi, F32)
            if t[0] == "sir": return np.array(t[1], F32)
            if t[0] == "metall": return np.array((255, 255, 255), F32)
            return marmar(h, w, u % 9999, K) if t[0] == "marmar" else yogoch(h, w, u % 9999, K) if t[0] == "yogoch" else taralgan(h, w, u % 9999, t[1])
        # joylashuv: emblema tepada, nomi ostidagi lavhada
        ly, lh, mr, mx, my = 236 * K, 244 * K, 134 * K, w / 2, 146 * K; zb = 268 * K; za = lh + ly - 24 * K; tcy = (zb + za) / 2 + 4 * K
        chet = {"kapsula": 74, "qiya": 74, "bayroq": 70}.get(s["lav"], 44) * K
        o, qat = qatorla(matn, yol, w - 24 * K - 2 * chet, (za - zb) * 1.34)
        if len(qat) > 1: o = int(o * .88); tcy += 7 * K  # emblemaga tegmasin
        f = ImageFont.truetype(yol, o); en = max(f.getbbox(q)[2] - f.getbbox(q)[0] for q in qat)
        lw = float(np.clip(en + 2 * chet, 560 * K, w - 24 * K)); lx = (w - lw) / 2
        LV = lambda i: shakl(lavha_chiz(s["lav"], lx, ly, lw, lh, i * K, K), h, w); EV = lambda i: shakl(emblema_shakl(s["em"], mx, my, mr - i * K), h, w)
        def emb(d):
            fi = str(SH / "fa-solid-900.ttf"); t = belgi
            if harfli: t = asos.harflar(nom, soha).replace("ʻ", "‘"); fi = shrift([Path(yol).name] + KR, t, 60)
            g = ImageFont.truetype(fi, 200); l, a, r, b = g.getbbox(t); g = ImageFont.truetype(fi, int(200 * min(146 * K / (r - l), 132 * K / (b - a)))); l, a, r, b = g.getbbox(t)
            d.text((mx - (l + r) / 2, my - (a + b) / 2), t, font=g, fill=255)
        L, Li, M, Mi, Ha, Em = LV(0), LV(13), EV(0), EV(17), shakl(lambda d: yoz(d, qat, yol, o, w / 2, tcy), h, w), shakl(emb, h, w)
        neonli = s["harf"] == "neon"
        # balandliklar, birlik: hoshiya 24, lavha yuzi 17, emblema 34, harflar yuzdan 11-15 baland
        z = np.where(L > .5, 17 + bort(L, 7 * K, 7), 0).astype(F32); z = np.where(Li > .5, 24 - bort(Li, 5 * K, 7), z)
        hq = ichki(Ha); qalin = max(3 * K, float(np.percentile(hq[hq > 0], 97))); yirik = qalin > 5 * K
        if not neonli: z = np.where(Ha > .5, 17 + 7 + bort(Ha, 5 * K if yirik else qalin, 7, "yumaloq" if yirik else "qirra"), z)
        zm = np.where(M > .5, 27 + bort(M, 8 * K, 9), 0); zm = np.where(Mi > .5, 36 - bort(Mi, 6 * K, 9), zm)
        if s["med"][0] in ("*", "metall"): zm = np.where(Mi > .5, 27 + bort(Mi, 6 * K, -0.) + bort(Mi, 62 * K, 9), zm)  # bo'rtgan yuz
        if not neonli: zm = np.where(Em > .5, np.maximum(zm, 27) + 7 + bort(Em, 7 * K, 7), zm)
        z = np.where(M > .5, np.maximum(zm, z), z).astype(F32); jm = np.maximum(L, M)
        kat = 2; J2 = np.maximum(shakl(lavha_chiz(s["lav"], lx * kat, ly * kat, lw * kat, lh * kat, 0, K * kat), h * kat, w * kat), shakl(emblema_shakl(s["em"], mx * kat, my * kat, mr * kat), h * kat, w * kat))
        d2 = cv2.resize(cv2.GaussianBlur(cv2.distanceTransform((J2 > .5).astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform((J2 <= .5).astype(np.uint8), cv2.DIST_L2, 5), (0, 0), 1.6 * K), (w, h), interpolation=cv2.INTER_AREA) / (kat * K)
        zt = cv2.dilate(z, np.ones((9, 9), np.uint8)); z = np.where(jm > .5, z, zt); z = cv2.GaussianBlur(z, (0, 0), .85 * K).astype(F32)
        gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8 * K, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8 * K; nn = 1 / np.sqrt(gx * gx + gy * gy + 1); nx, ny = [cv2.GaussianBlur(-g * nn, (0, 0), .8 * K) for g in (gx, gy)]
        y, x = np.mgrid[0:h, 0:w].astype(F32); X, Y = x / w * 2 - 1, y / h * 2 - 1  # tekis yuzaga yengil egrilik: aks o'zgarib turadi
        med = M > .5; nx = nx + np.where(med, (x - mx) / mr * .16, X * .13); ny = ny + np.where(med, (y - my) / mr * .16, (y - (ly + lh / 2)) / lh * .34)
        ny = ny + np.where(Ha > .5, (y - tcy) / lh * .35, 0); nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)); q = 1 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-6); nx, ny = nx * q, ny * q
        ao = np.clip(1 - (cv2.GaussianBlur(z, (0, 0), 7 * K) - z).clip(0, None) / 9 - (cv2.GaussianBlur(z, (0, 0), 2.5 * K) - z).clip(0, None) / 14, .15, 1)
        # materiallar: 0 hoshiya, 1 lavha, 2 harf, 3 emblema hoshiyasi, 4 emblema yuzi, 5 belgi, 7 yon yo'lak rangi
        kengay = lambda m: cv2.dilate(m, np.ones((3, 3), np.uint8)) > .5
        id_ = np.zeros((h, w), np.uint8); id_[(Li > .5) & ~med] = 1; id_[med] = 3; id_[Mi > .5] = 4
        if not neonli: id_[kengay(Ha) & ~med] = 2; id_[kengay(Em)] = 5
        alb = np.empty((h, w, 3), F32); alb[:] = ozi
        for i, t in ((1, s["yuza"]), (4, s["med"])): m_ = id_ == i; r = tekst(t); alb[m_] = r[m_] if r.ndim == 3 else r
        mh = "xrom" if s["hosh"] == "*" else s["hosh"]; mb = "xrom" if s["med"][0] == "*" else None if s["med"][0] == "metall" else s["harf"]
        if mb is None: alb[id_ == 5] = (8, 92, 66)
        mt = lambda t, k=1.: (0, 0, k) if t in ("*", None) else (1, RAMPA[t], 1)
        yal = lambda t: (1, RAMPA[t[1]], 1) if t[0] == "metall" else (0, 0, {"marmar": .55, "yogoch": .42, "taroq": .45}.get(t[0], .75))
        yolak = neon if neonli else ozi
        self.mat = np.array([mt(s["hosh"], .9), yal(s["yuza"]), mt("oltin" if neonli else s["harf"], .9), mt(mh), yal(s["med"]), mt(mb if not neonli else "oltin", .9), (0, 0, 0), [c / 255 for c in yolak]], F32)
        em = None
        if neonli:
            em = np.zeros((h, w, 3), F32)
            for m_, rg, k0 in ((Em, neon, M), (Ha, NEON[(NEON.index(neon) + 1) % 4], L)):
                b = np.ones((max(2, int(4 * K)),) * 2, np.uint8); ring = cv2.GaussianBlur(np.clip(cv2.dilate(m_, b) - cv2.erode(m_, b), 0, 1), (0, 0), 1.1 * K); rg = np.array(rg, F32)
                for s_, k_ in ((26 * K, .9), (10 * K, .7), (4 * K, .6)): em += (cv2.GaussianBlur(ring, (0, 0), s_) * k_ * (k0 > .5))[..., None] * rg
                em += (np.clip(ring * 1.5, 0, 1))[..., None] * (rg * .35 + 165)
            em = np.ascontiguousarray(em.clip(0, 255).astype(np.uint8))
        self.ramp = np.ascontiguousarray(np.stack([METALL[k] for k in METALL]) / 255).astype(F32)
        T = float(z[jm > .5].max()) + 2; pol = h / K - (ly + lh) / K
        self.t = [np.ascontiguousarray(a.astype(F32)) for a in (z, d2, nx, ny, ao)] + [np.ascontiguousarray(id_), np.ascontiguousarray(alb.clip(0, 255).astype(np.uint8)), em]
        p = lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p); fl = ctypes.c_float
        self.j = ctypes.c_void_p(C.jism_och(w, h, fl(K), fl(T), fl(pol), *[p(a) for a in self.t], p(self.ramp), p(self.mat)))
        self.t = [self.t[1], em]  # qolganini C nusxalab oldi, xotira bo'shaydi
    def kadr(self, prm, W, H, fon=1, chiq=None):
        """prm: burilish, og'ish_x, og'ish_z, balandlik, kamera_tik, kamera_yon, masshtab, nishon_y"""
        k = 3 if fon else 4; chiq = np.empty((H, W, k), np.uint8) if chiq is None else chiq
        C.chiz_kadr(self.j, (ctypes.c_float * 8)(*prm), W, H, fon, chiq.ctypes.data_as(ctypes.c_void_p), chiq.strides[0]); return chiq

def tozala():
    """Bo'shagan xotirani tizimga qaytaradi: serverda bor-yo'g'i 512 MB."""
    gc.collect()
    try: ctypes.CDLL("libc.so.6").malloc_trim(0)
    except OSError: pass

# ---------- harakat ----------
TUSH, YER = .52, 1.0       # polga tegish va aylanish boshlanishi, soniya
def holat(t, fps, N, masshtab, nishon):
    """t soniyadagi holat: tushadi, sakrab turadi, to'liq aylanadi (har yarim aylanishda kamera ustidan ko'rsatadi).
    N: yarim aylanishdagi kadrlar soni; tomonlar bir xil bo'lgani uchun ikkinchi yarmi takror chizilmaydi."""
    if t < TUSH: y = 860 * (1 - (t / TUSH) ** 2)
    else:
        y, q, v = 0., t - TUSH, .26
        for bal in (80., 16.):
            if q < v: y = bal * 4 * (q / v) * (1 - q / v); break
            q -= v; v *= .5
    q = t - TUSH; s = math.exp(-6 * q) if q > 0 else 1; s = 0 if t >= YER else s
    ox = .16 * (1 - t / TUSH) if q < 0 else -.05 * s * math.sin(q * 15); oz = -.13 * (1 - t / TUSH) if q < 0 else .035 * s * math.sin(q * 13)
    e = .48; w = math.pi * fps / N; D = 2 * math.pi / w + e; r = t - YER  # tezlashish, tekis aylanish, sekinlashish
    bur = 0 if r <= 0 else 2 * math.pi if r >= D else w * r * r / (2 * e) if r < e else w * (r - e / 2) if r < D - e else 2 * math.pi - w * (D - r) ** 2 / (2 * e)
    ust = math.sin(bur) ** 2; bur = bur % math.pi if r > 0 else -.8 * (1 - min(1, t / TUSH) ** 1.5)
    return tuple(round(v, 5) for v in (bur, ox, oz, y, .11 + .60 * ust, 0., masshtab * (1 - .03 * ust), nishon - 14 * ust))
def uzunlik(fps, N, tin): return int((YER + .48 + 2 * N / fps + tin) * fps)

def kodla(W, H, fps, yol, crf, preset="veryfast"):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                             "-c:v", "libx264", "-preset", preset, "-threads", "1", "-x264-params", "rc-lookahead=8:sync-lookahead=0:ref=2:bframes=2", "-crf", str(crf), "-an", "-movflags", "+faststart", str(yol)], stdin=subprocess.PIPE)

def animatsiya(nom, soha, n, yol, W=1080, H=1080, fps=30, N=66, K=1.5, masshtab=.86, nishon=205, crf=17, tin=1.1):
    """Logotip tepadan tushib, oldi, yoni, orqasi va ustini ko'rsatib aylanadi. Takror kadrlar diskdan olinadi."""
    j = Jism(nom, soha, n, K); tozala(); f = kodla(W, H, fps, yol, crf); bor, kad = {}, np.empty((H, W, 3), np.uint8)
    with tempfile.TemporaryFile() as d:
        for i in range(uzunlik(fps, N, tin)):
            p = holat(i / fps, fps, N, masshtab, nishon); q = tuple(round(v, 3) for v in p)
            if q in bor: d.seek(bor[q] * kad.nbytes); b = d.read(kad.nbytes)
            else: b = j.kadr(p, W, H, 1, kad).tobytes(); bor[q] = len(bor); d.seek(bor[q] * kad.nbytes); d.write(b)
            f.stdin.write(b)
    f.stdin.close(); assert f.wait() == 0

def variant(nom, soha, n, yol): animatsiya(nom, soha, n, yol, 720, 540, 25, 44, .95, .80, 214, 20, .8)

def rasm(nom, soha, n, yol):
    """Shaffof fonli tiniq rasm (videoga qo'yish uchun)."""
    im = Image.fromarray(Jism(nom, soha, n, 2.).kadr((0, 0, 0, 0, .0, 0, .97, 248), 1600, 900, 0), "RGBA"); im.crop(im.getbbox()).save(yol)

if __name__ == "__main__":  # alohida jarayon: xotira ish tugagach bo'shaydi
    amal, nom, soha, n, yol = sys.argv[1:6]
    {"variant": variant, "animatsiya": animatsiya, "rasm": rasm}[amal](nom, soha, int(n), yol)
