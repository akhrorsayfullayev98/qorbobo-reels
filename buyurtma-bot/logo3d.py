"""Haqiqiy 3D logotip: har bir harf, tokcha va emblema alohida jism (oltin, xrom, marmar, yog'och, sir, neon),
logo3d.c ularni yorug'lik, aks va soya bilan chizadi. Harflar tepadan navbat bilan, to'rt xil usulda tushadi,
keyin butun logotip aylanib oldi, yoni, orqasi va ustini ko'rsatadi. Bir xil nom va raqam doim bir xil natija beradi."""
import ctypes, gc, math, os, subprocess, sys, zlib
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
    return np.array([26, 28, 38], F32) + t[..., None] * np.array([190, 168, 150], F32) + (n * 26)[..., None]  # qora marmar, och tomirli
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
def bosh_harf(nom):
    m = nom.replace("ʻ", "‘").replace("'", "‘").replace("`", "‘").replace("ʼ", "’"); return " ".join(m.upper().split())
def bolakla(qator):
    """Qatorni alohida tushadigan bo'laklarga ajratadi; O‘ va G‘ belgisi bilan bitta bo'lak."""
    b = []
    for c in qator:
        if b and c in "‘’" and b[-1] != " ": b[-1] += c
        else: b.append(c)
    return b
def qatorla(matn, yol, eni, dizayn):
    """1-3 qatorli eng yirik joylashuv, qatorlar eni bir-biriga yaqin: [(qator, harf balandligi)], tepadan pastga."""
    f = ImageFont.truetype(yol, 200); l, t, r, b = f.getbbox("H"); bal = b - t; s = matn.split(); eng = None
    def en(q): return sum(.3 if c == " " else f.getlength(c) / bal + ORA for c in bolakla(q))
    for q in [[matn]] + [[" ".join(s[:i]), " ".join(s[i:])] for i in range(1, len(s))] + [[" ".join(s[:i]), " ".join(s[i:k]), " ".join(s[k:])] for i in range(1, len(s)) for k in range(i + 1, len(s))]:
        e = [en(x) for x in q]; past = min(eni / max(e), dizayn[len(q) - 1] / sum(min(1.6, max(e) / x) for x in e)); h = [past * min(1.6, max(e) / x) for x in e]
        k = sum(a * a * x for a, x in zip(h, e)) * (1, .92, .8)[len(q) - 1]  # harflar egallagan yuza
        if eng is None or k > eng[0]: eng = (k, list(zip(q, h)))
    return eng[1]

# ---------- uslublar ----------
# hosh: harf chetining va yonining materiali, yuz: harf yuzi ("kes": o'rtasigacha qirrali), em: emblema shakli
INGICHKA = {"Gloock-Regular.ttf": .034, "Lora-BoldItalic.ttf": .02, "YoungSerif-Regular.ttf": .012, "ArsenalSC-Regular.ttf": .035}  # ingichka chiziqlari uzilib qolmasin
ORA = .13  # harflar orasi, harf balandligiga nisbatan
KR = ["ArsenalSC-Regular.ttf", "Tektur-Medium.ttf", "Lora-BoldItalic.ttf", "FiraSans-Black.ttf"]
USLUB = [
 dict(nom="Quyma oltin", em="doira", yuz=("kes",), hosh="oltin", med=("sir", (12, 34, 88)), sh=["Gloock-Regular.ttf", "Lora-BoldItalic.ttf"]),
 dict(nom="Xrom va qizil", em="olti", yuz=("sir", (176, 12, 26)), hosh="xrom", med=("taroq", (44, 48, 56)), sh=["BigShoulders-Bold.ttf", "Tektur-Medium.ttf"]),
 dict(nom="Qora marmar va pushti oltin", em="qalqon", yuz=("marmar",), hosh="pushti", med=("marmar",), sh=["YoungSerif-Regular.ttf", "Lora-BoldItalic.ttf"]),
 dict(nom="Zumrad va oltin", em="doira", yuz=("sir", (4, 92, 66)), hosh="oltin", med=("metall", "oltin"), sh=["NationalPark-Bold.ttf", "FiraSans-Black.ttf"]),
 dict(nom="Yongʻoq yogʻochi va jez", em="kvadrat", yuz=("yogoch",), hosh="jez", med=("yogoch",), sh=["EricaOne-Regular.ttf", "FiraSans-Black.ttf"]),
 dict(nom="Rangli sir va xrom", em="kvadrat", yuz=("*",), hosh="xrom", med=("*",), sh=["Outfit-Bold.ttf", "FiraSans-Black.ttf"]),
 dict(nom="Qora poʻlat va mis", em="olti", yuz=("taroq", (40, 42, 48)), hosh="mis", med=("taroq", (30, 31, 36)), sh=["Boldonse-Regular.ttf", "Tektur-Medium.ttf"]),
 dict(nom="Oq keramika", em="doira", yuz=("sir", (246, 244, 240)), hosh="*", med=("*",), sh=["WorkSans-BoldItalic.ttf", "Lora-BoldItalic.ttf"]),
 dict(nom="Neon", em="kvadrat", yuz=("taroq", (20, 22, 34)), hosh="xrom", med=("taroq", (14, 16, 26)), neon=1, sh=["Tektur-Medium.ttf"]),
]
NEON = [(40, 220, 255), (255, 70, 170), (90, 255, 150), (255, 176, 40)]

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
C.jism_och.restype = C.sahna_och.restype = ctypes.c_void_p
RAMPA = {n: i for i, n in enumerate(METALL)}

class Jism:
    """Bitta qattiq jism: balandlik xaritasi (z, birlik), chet niqobi (J2, ikki barobar aniqlikda) va materiallar."""
    def __init__(self, z, J2, id_, alb, mat, K, em=None, oyna=1, egri=(.12, .2), pol=0.):
        h, w = z.shape; jm = cv2.resize(J2, (w, h), interpolation=cv2.INTER_AREA); q = (J2 > .5).astype(np.uint8)
        d2 = cv2.resize(cv2.GaussianBlur(cv2.distanceTransform(q, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - q, cv2.DIST_L2, 5), (0, 0), 1.5 * K), (w, h), interpolation=cv2.INTER_AREA) / (2 * K)
        z = z.astype(F32); z = np.where(jm > .5, z, cv2.dilate(np.where(jm > .5, z, 0), np.ones((9, 9), np.uint8))); z = cv2.GaussianBlur(z, (0, 0), .85 * K).astype(F32)
        gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8 * K, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8 * K; nn = 1 / np.sqrt(gx * gx + gy * gy + 1); nx, ny = [cv2.GaussianBlur(-g * nn, (0, 0), .8 * K) for g in (gx, gy)]
        y, x = np.mgrid[0:h, 0:w].astype(F32); nx = nx + (x / w * 2 - 1) * egri[0]; ny = ny + (y / h * 2 - 1) * egri[1]  # yengil egrilik: aks o'zgarib turadi
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)); q = 1 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-6); nx, ny = nx * q, ny * q
        ao = np.clip(1 - (cv2.GaussianBlur(z, (0, 0), 7 * K) - z).clip(0, None) / 9 - (cv2.GaussianBlur(z, (0, 0), 2.5 * K) - z).clip(0, None) / 14, .15, 1)
        t = [np.ascontiguousarray(a.astype(F32)) for a in (z, d2, nx, ny, ao)] + [np.ascontiguousarray(id_.astype(np.uint8)), np.ascontiguousarray(alb.clip(0, 255).astype(np.uint8)), em]
        self.mat = np.ascontiguousarray(np.array(mat, F32)); p = lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p); fl = ctypes.c_float
        self.j = ctypes.c_void_p(C.jism_och(w, h, fl(K), fl(float(z[jm > .5].max()) + 2), fl(pol), *[p(a) for a in t], p(RAMPALAR), p(self.mat), oyna))
        self.t = [t[1], em]  # qolganini C nusxalab oldi, xotira bo'shaydi
RAMPALAR = np.ascontiguousarray(np.stack([METALL[k] for k in METALL]) / 255).astype(F32)

class Logo:
    """Butun logotip: jismlar va ularning joyi (x, tagi, turi, qatori)."""
    def __init__(self, nom, soha, n, K=1.):
        self.K = K; self.u = u = zlib.crc32(asos.soda(nom).encode()); s = self.s = USLUB[(u + n) % len(USLUB)]; davr = n // len(USLUB)
        _, belgilar, ranglar, *_ = asos.SOHA.get(soha) or asos.SOHA["boshqa"]
        self.ozi = tuple(min(255, int(v * 1.25 + 12)) for v in asos.rgb(ranglar[(u + n) % 3])); belgi = chr(asos.BELGI[belgilar[(u // 7 + n) % 3]]); harfli = (u // 3 + n + davr) % 4 == 3
        self.neon = NEON[(u + n + davr) % 4] if s.get("neon") else None; self.tur = (u // 5 + n) % 4; matn = bosh_harf(nom)
        shr = s["sh"] if davr == 0 or any("А" <= c <= "ӿ" for c in matn) else [USLUB[(u + n + 4) % len(USLUB)]["sh"][0]]
        self.yol = shrift(shr + s["sh"] + KR, matn, 60); qat = qatorla(matn, self.yol, 860, (215, 300, 315)); mr = (104, 92, 78)[len(qat) - 1]; TB = 12
        self.jism, self.joy, bor_, y, sinf = [], [], {}, 0., []
        f = ImageFont.truetype(self.yol, 200); l, t, r, b = f.getbbox("H"); hq = ichki(shakl(lambda d: d.text((-l, -t), "H", font=f, fill=255), b - t, r - l)); yarim = float(np.percentile(hq[hq > 0], 96)) / (b - t)
        self.qalinlash = max(INGICHKA.get(Path(self.yol).name, 0.), .092 - yarim); kengl = []  # ingichka shrift 3D uchun yo'g'onlashtiriladi
        for qi, (q, bal) in enumerate(reversed(qat)):  # pastki qator birinchi quriladi
            m = bal / (b - t); b_ = bolakla(q); e = [bal * .3 if c == " " else f.getlength(c) * m + bal * ORA for c in b_]; x = -sum(e) / 2; kengl.append(sum(e))
            for c, w in zip(b_, e):
                if c != " ":
                    k = c, round(bal)
                    if k not in bor_: bor_[k] = self.harf(c, bal)
                    j, dx, past = bor_[k]; self.jism.append(j); self.joy.append((x + w / 2 + dx, y + past, "harf", qi))
                x += w
            y += bal; self.jism.append(None); self.joy.append((0., y, "tokcha", qi)); y += TB
        for i, j in enumerate(self.joy):
            if j[2] == "tokcha": self.jism[i] = self.tokcha(max(kengl[j[3]:j[3] + 2]) + 4, TB)
        self.jism.append(self.emblema(belgi, asos.harflar(nom, soha).replace("ʻ", "‘") if harfli else None, mr)); self.joy.append((0., y - 3, "emblema", len(qat)))
        self.bal = y - 3 + 2 * mr
    def mt(self, t, k=.9): return (0, 0, k) if t == "*" else (1, RAMPA[t], 1)
    def yal(self, t): return (1, RAMPA[t[1]], 1) if t[0] == "metall" else (0, 0, {"marmar": .55, "yogoch": .42, "taroq": .45}.get(t[0], .8))
    def tekst(self, t, h, w, u):
        if t[0] == "*": return np.array(self.ozi, F32)
        if t[0] in ("sir", "metall", "kes"): return np.array(t[1] if t[0] == "sir" else (255, 255, 255), F32)
        K = self.K; return marmar(h, w, u % 9999, K) if t[0] == "marmar" else yogoch(h, w, u % 9999, K) if t[0] == "yogoch" else taralgan(h, w, u % 9999, t[1])
    def yolak(self): return [c / 255 for c in (self.neon or ((14, 44, 120) if self.s["hosh"] == "oltin" and self.s["yuz"][0] == "kes" else (240, 240, 236) if self.s["hosh"] == "*" else self.ozi))]
    def nur(self, m, rg, jm):
        K = self.K; b = np.ones((max(2, int(3 * K)),) * 2, np.uint8); ring = cv2.GaussianBlur(np.clip(cv2.dilate(m, b) - cv2.erode(m, b), 0, 1), (0, 0), 1.0 * K); rg = np.array(rg, F32); em = np.zeros(m.shape + (3,), F32)
        for s_, k_ in ((16 * K, .7), (7 * K, .6), (3 * K, .6)): em += (cv2.GaussianBlur(ring, (0, 0), s_) * k_ * (jm > .5))[..., None] * rg
        return np.ascontiguousarray((em + np.clip(ring * 1.5, 0, 1)[..., None] * (rg * .35 + 165)).clip(0, 255).astype(np.uint8))
    def harf(self, c, bal):
        """Bitta harf jismi; (jism, x siljishi, tagining balandligi) qaytaradi."""
        K, s = self.K, self.s; f = ImageFont.truetype(self.yol, 200); l, t, r, b = f.getbbox("H"); f = ImageFont.truetype(self.yol, max(8, round(200 * bal * 2 * K / (b - t)))); l, t, r, b = f.getbbox("H")
        sw = round(self.qalinlash * (b - t)); l, t, r, b = f.getbbox("H", stroke_width=sw)
        L, T_, R, B = f.getbbox(c, stroke_width=sw); m = shakl(lambda d: d.text((-L, -T_), c, font=f, fill=255, stroke_width=sw), B - T_, R - L); ust, past = max(0, T_ - t), max(0, b - B); chek = (b - t) - ust - past
        if m.shape[0] > chek: m = cv2.resize(m, (m.shape[1], max(4, chek)), interpolation=cv2.INTER_AREA)  # quyrug'i yoki belgisi bor harf qatorga sig'adi
        g = int(8 * K) * 2; m = cv2.resize(m, None, fx=2 * K * bal / (b - t), fy=2 * K * bal / (b - t), interpolation=cv2.INTER_AREA) if sw else m; past *= 2 * K * bal / (b - t); m = cv2.copyMakeBorder(m, g, g + m.shape[0] % 2, g, g + m.shape[1] % 2, cv2.BORDER_CONSTANT); h, w = m.shape[0] // 2, m.shape[1] // 2
        J = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA); d = ichki(J); yarim = float(np.percentile(d[d > 0], 96)); A = bal * .115; hosh = min(5.5 * K, yarim * .42)
        id_ = np.zeros((h, w), np.uint8); alb = np.empty((h, w, 3), F32); alb[:] = self.ozi; em = None; u = self.u + zlib.crc32(c.encode())
        if s["yuz"][0] == "kes": z = A + bort(J, max(yarim, 2), min(15, yarim / K * .8), "qirra")
        else:
            ich = np.where(d > hosh, 1, 0).astype(F32); q = hosh / K; z = A + bort(J, hosh * .6, q * .8)
            z = np.where(ich > .5, A + q * .8 - bort(ich, 2.5 * K, 3.2) + (bort(ich, max(2, yarim - hosh), 7) if s["yuz"][0] in ("*", "sir") else 0), z); id_[ich > .5] = 1
            r_ = self.tekst(s["yuz"], h, w, u); alb[ich > .5] = r_[ich > .5] if r_.ndim == 3 else r_
            if self.neon: em = self.nur(np.where(d > hosh + max(1., (yarim - hosh) * .42), 1, 0).astype(F32), NEON[(NEON.index(self.neon) + 1) % 4], ich)
        mat = [self.mt(s["hosh"]), self.yal(s["yuz"]) if s["yuz"][0] != "kes" else (0, 0, 0)] + [(0, 0, 0)] * 5 + [self.yolak()]
        # tayanch: getlength bo'yicha markazdan harf markazigacha
        dx = ((L + R) / 2 - f.getlength(c) / 2) * bal / (b - t); return Jism(z, m, id_, alb, mat, K, em, 1, (.16, .26), g / 2 / K), dx, past / (2 * K)
    def tokcha(self, en, bal):
        K = self.K; g = int(5 * K); h, w = int(bal * K) + 2 * g, int(en * K) + 2 * g; ch = lambda k: (lambda d: d.rounded_rectangle((g * k, g * k, (w - g) * k - 1, (h - g) * k - 1), 5 * K * k, fill=255))
        J = shakl(ch(1), h, w); alb = np.empty((h, w, 3), F32); alb[:] = self.ozi
        return Jism(self.qalin() + bort(J, 5 * K, 5), shakl(ch(2), h * 2, w * 2), np.zeros((h, w)), alb, [self.mt(self.s["hosh"])] + [(0, 0, 0)] * 6 + [self.yolak()], K, None, -1, (.22, .5), g / K)
    def qalin(self): return 30.
    def emblema(self, belgi, harflar, mr):
        K, s = self.K, self.s; S = int((mr * 2.12 + 16) * K); R = mr * K; mx = my = S / 2; EV = lambda i, k=1: shakl(emblema_shakl(s["em"], mx * k, my * k, (R - i * K) * k), S * k, S * k)
        def emb(d):
            fi, t = str(SH / "fa-solid-900.ttf"), belgi
            if harflar: t = harflar; fi = shrift([Path(self.yol).name] + KR, t, 60)
            g = ImageFont.truetype(fi, 200); l, a, r, b = g.getbbox(t); g = ImageFont.truetype(fi, int(200 * min(1.08 * R / (r - l), .98 * R / (b - a)))); l, a, r, b = g.getbbox(t)
            d.text((mx - (l + r) / 2, my - (a + b) / 2), t, font=g, fill=255)
        M, Mi, Em = EV(0), EV(13), shakl(emb, S, S); z = 24 + bort(M, 7 * K, 8); z = np.where(Mi > .5, 32 - bort(Mi, 5 * K, 8), z)
        if s["med"][0] in ("*", "metall"): z = np.where(Mi > .5, 24 + bort(Mi, .55 * R, 8), z)
        if not self.neon: z = np.where(Em > .5, np.maximum(z, 24) + 6 + bort(Em, 6 * K, 6), z)
        id_ = np.zeros((S, S), np.uint8); id_[Mi > .5] = 4; em = None
        if self.neon: em = self.nur(Em, self.neon, M)
        else: id_[cv2.dilate(Em, np.ones((3, 3), np.uint8)) > .5] = 5
        alb = np.empty((S, S, 3), F32); alb[:] = self.ozi; r = self.tekst(s["med"], S, S, self.u); alb[id_ == 4] = r[id_ == 4] if r.ndim == 3 else r
        mb = "xrom" if s["med"][0] == "*" or s["hosh"] == "*" else None if s["med"][0] == "metall" else s["hosh"]
        if mb is None: alb[id_ == 5] = (8, 92, 66)
        mat = [self.mt("xrom" if s["hosh"] == "*" else s["hosh"])] + [(0, 0, 0)] * 3 + [self.yal(s["med"]), self.mt(mb) if mb else (0, 0, .8), (0, 0, 0), self.yolak()]
        past = np.nonzero(M.max(1) > .5)[0][-1]; return Jism(z, EV(0, 2), id_, alb, mat, K, em, -1, (.16, .16), (S - 1 - past) / K)

class Karta:
    """Mijozning o'z logotipi: xrom hoshiyali, ikki tomoni ham o'qiladigan qalin lavha. Rasm qayta chizilmaydi, o'zi qo'yiladi."""
    def __init__(self, yol, K=1., eni=860, boyi=600):
        im = Image.open(yol); im.seek(0); im = im.convert("RGBA"); a = np.asarray(im); al = a[..., 3]; shaffof = (al < 40).mean() > .02
        if shaffof: y, x = np.nonzero(al > 20)
        chet = np.concatenate([a[0, :, :3], a[-1, :, :3], a[:, 0, :3], a[:, -1, :3]]).astype(F32); fon = np.median(chet, 0); bir = np.abs(chet - fon).max(1).mean() < 14
        if shaffof: fon = np.array([250, 250, 250] if a[al > 128][:, :3].mean() < 190 else [18, 26, 48], F32)  # och logotip to'q lavhada ko'rinadi
        elif bir: y, x = np.nonzero(np.abs(a[..., :3].astype(F32) - fon).max(2) > 24)
        if (shaffof or bir) and len(x): im = im.crop((x.min(), y.min(), x.max() + 1, y.max() + 1)); chek = .1  # bo'sh chetlari qirqiladi, lavhada tekis hoshiya qoladi
        else: chek = 0.
        w, h = im.size; nis = max(.55, min(3.2, (w + 2 * chek * max(w, h) * .8) / (h + 2 * chek * max(w, h) * .8))); e = min(eni, boyi * nis); b = e / nis; g, hs = 8, 15
        S = lambda v: int(round(v * K)); H_, W_ = S(b + 2 * g), S(e + 2 * g); r = min(e, b) * .13; ch = lambda k, i, rr: shakl(lambda d: d.rounded_rectangle(((g + i) * K * k, (g + i) * K * k, (e + g - i) * K * k - 1, (b + g - i) * K * k - 1), rr * K * k, fill=255), H_ * k, W_ * k)
        J, Ic = ch(1, 0, r), ch(1, hs, max(4, r - hs)); z = 26 + bort(J, 8 * K, 10); z = np.where(Ic > .5, 30 - bort(Ic, 4 * K, 4), z)
        ew, eh = e - 2 * hs, b - 2 * hs; m = min(ew * (1 - chek * 1.2) / w, eh * (1 - chek * 1.2) / h) if chek else max(ew / w, eh / h); q = np.asarray(im.resize((max(1, S(w * m)), max(1, S(h * m))), Image.LANCZOS), F32); lav = np.empty((H_, W_, 3), F32); lav[:] = fon
        oy, ox = (H_ - q.shape[0]) // 2, (W_ - q.shape[1]) // 2; y0, x0, y1, x1 = max(0, oy), max(0, ox), min(H_, oy + q.shape[0]), min(W_, ox + q.shape[1]); q = q[y0 - oy:y1 - oy, x0 - ox:x1 - ox]; lav[y0:y1, x0:x1] = lav[y0:y1, x0:x1] * (1 - q[..., 3:] / 255) + q[..., :3] * q[..., 3:] / 255
        id_ = np.where(Ic > .5, 1, 0); em = np.where(Ic[..., None] > .5, lav * .5, 0).clip(0, 255).astype(np.uint8); alb = np.where(Ic[..., None] > .5, lav * .5, 255)  # yarmi o'z nuri: ranglari buzilmaydi
        self.K, self.tur, self.bal = K, 1, b; self.jism = [Jism(z, ch(2, 0, r), id_, alb, [(1, RAMPA["xrom"], 1), (0, 0, .35)] + [(0, 0, 0)] * 5 + [(.92, .93, .95)], K, np.ascontiguousarray(em), -1, (.05, .08), g)]; self.joy = [(0., 0., "emblema", 0)]; self.eni = e

class Sahna:
    def __init__(self, logo, W, H, fon=1):
        self.l, self.W, self.H, self.kad = logo, W, H, np.zeros((H, W, 3 if fon else 4), np.uint8); self.s = ctypes.c_void_p(C.sahna_och(W, H, fon))
        for j in logo.jism: C.sahna_qosh(self.s, j.j)
    def chiz(self, hol, kamera):
        a = np.ascontiguousarray(np.array(hol, F32)); C.sahna_kadr(self.s, a.ctypes.data_as(ctypes.c_void_p), (ctypes.c_float * 4)(*kamera), self.kad.ctypes.data_as(ctypes.c_void_p), self.kad.strides[0]); return self.kad

def tozala():
    """Bo'shagan xotirani tizimga qaytaradi: serverda bor-yo'g'i 512 MB."""
    gc.collect()
    try: ctypes.CDLL("libc.so.6").malloc_trim(0)
    except OSError: pass

# ---------- harakat ----------
EMB_TEZ = 2 * math.pi / 7  # emblema 7 soniyada bir marta aylanadi
EMB_SEK = 4.
KARTA_KOR = 3.5  # mijoz lavhasi o'tishdan oldin ko'rinib turadigan vaqt, soniya
TUSH = .78  # bitta harfning tushish vaqti, soniya
class Harakat:
    yuqori = 840  # tushish boshlanadigan balandlik; tik kadrda kattaroq kerak
    """Vaqt bo'yicha holat. Tushish usullari: 0 navbat bilan, 1 o'z o'qida buralib, 2 ag'darilib o'rtadan chetga, 3 g'ildirab chetdan o'rtaga."""
    def __init__(self, l, davr, tin):
        self.l, self.davr = l, davr; harf = sum(j[2] == "harf" for j in l.joy); ora = min(.36, max(.11, 4.4 / max(1, harf))); t = .15; self.bosh = [0.] * len(l.joy); self.tomon = [0] * len(l.joy)
        for q in range(max(j[3] for j in l.joy) + 1):
            h = [i for i, j in enumerate(l.joy) if j[3] == q and j[2] == "harf"]; m = (len(h) - 1) / 2; tart = {0: range(len(h)), 1: range(len(h))}.get(l.tur) or sorted(range(len(h)), key=lambda i: (abs(i - m) if l.tur == 2 else -abs(i - m), i))
            for k, i in enumerate(tart): self.bosh[h[i]] = t + k * ora; self.tomon[h[i]] = -1 if (i < m or (i == m and q % 2)) else 1
            t += len(h) * ora
            for i, j in enumerate(l.joy):
                if j[3] == q and j[2] != "harf": t += .42 if j[2] == "tokcha" else .25; self.bosh[i] = t; t += .5
        self.tola = max(self.bosh) + TUSH + .95; self.tolqin = self.tola if l.tur in (0, 3) else None; self.xs = [j[0] for j in l.joy]
        if self.tolqin: self.tola += .75 + 1.0 + .1
        if not harf: self.tola = self.bosh[0] + TUSH + KARTA_KOR  # yakka lavha yarim aylanib, ikki tomonini ko'rsatib ulguradi
        self.jami = self.tola + davr + tin
    def jism(self, i, t):
        x, y, tur, _ = self.l.joy[i]; q = t - self.bosh[i]
        if q < 0: return (x, 9e4, 0., 0., 0., 0.)  # navbati kelmagan: soyasi ham tushmaydi
        p = min(1, max(0, q / TUSH)); b = q - TUSH; T = self.tomon[i]; ry = rx = rz = dy = 0.
        if b < 0: dy = (self.yuqori - y) * (1 - p ** 1.9)
        else:
            for bal, v in ((30., .24), (7., .13)):
                if b < v: dy = bal * 4 * (b / v) * (1 - b / v); break
                b -= v
        b = q - TUSH; s = math.exp(-6.5 * b) if 0 <= b < 1. else 0; r = 1 - p
        if tur == "tokcha": rz = .16 * r + .012 * s * math.sin(b * 16)
        elif tur == "emblema":  # tushayotganda sal tezroq, qo'ngach 4 soniya davomida bilinmay sekinlashadi; oxirgi kadrda oldi bilan turadi
            c = max(0., min(1., b / EMB_SEK)); qosh = min(q, TUSH) + EMB_SEK * (c / 2 + math.sin(math.pi * c) / (2 * math.pi)); ry = EMB_TEZ * (t - self.jami + .9 * (qosh - TUSH - EMB_SEK / 2))
        else:
            k = self.l.tur; rz = .035 * s * T * math.sin(b * 17)
            if k == 0: rz += .42 * T * r; rx = .35 * r
            elif k == 1: ry = 2 * math.pi * r ** 1.3
            elif k == 2: rx = -2 * math.pi * r ** 1.1
            else: rz += -2 * math.pi * T * r ** 1.1
            if self.tolqin and t > self.tolqin:  # to'lqin: harflar birin-ketin o'z o'qida aylanib oladi
                w = min(1, max(0, (t - self.tolqin - .75 * (x + 430) / 860) / 1.0)); w = w * w * w * (w * (6 * w - 15) + 10); ry = 2 * math.pi * w if 0 < w < 1 else 0.
        return (x, y + dy, 0., ry, rx, rz)
    def kadr(self, t, masshtab, nishon):
        p = min(1, max(0, (t - self.tola) / self.davr)); s = p * p * p * (p * (6 * p - 15) + 10); e = .5 * s + .5 * (p - math.sin(2 * math.pi * p) / (2 * math.pi)); bur = 2 * math.pi * e; ust = math.sin(bur) ** 2
        bur = bur if 0 < p < 1 else 0.; h = [self.jism(i, t) for i in range(len(self.l.joy))]
        h[-1] = (*h[-1][:3], h[-1][3] - bur, *h[-1][4:])  # emblema logotip burilishiga qo'shilmaydi, bir xil sekin tezlikda aylanadi
        return h, (bur, .12 + .52 * ust, masshtab, nishon - 12 * ust)

def kodla(W, H, fps, yol, crf, preset="veryfast"):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                             "-c:v", "libx264", "-preset", preset, "-threads", "1", "-x264-params", "rc-lookahead=8:sync-lookahead=0:ref=2:bframes=2", "-crf", str(crf), "-an", "-movflags", "+faststart", str(yol)], stdin=subprocess.PIPE)

def animatsiya(nom, soha, n, yol, W=1080, H=1080, fps=25, K=1.5, masshtab=.86, nishon=212, crf=17, davr=6.6, tin=3.):
    """Harflar navbat bilan tushib joylashadi, keyin logotip hamma tomonini ko'rsatib aylanadi."""
    l = Logo(nom, soha, n, K); h = Harakat(l, davr, tin); s = Sahna(l, W, H); tozala(); f = kodla(W, H, fps, yol, crf); nishon += (l.bal - 430) * .45
    for i in range(int(h.jami * fps)): f.stdin.write(s.chiz(*h.kadr(i / fps, masshtab, nishon)).tobytes())
    f.stdin.close(); assert f.wait() == 0

def variant(nom, soha, n, yol): animatsiya(nom, soha, n, yol, 640, 540, 24, .85, .82, 206, 20, 5.2, 2.4)

def rasm(nom, soha, n, yol):
    """Shaffof fonli tiniq rasm (videoga qo'yish uchun)."""
    l = Logo(nom, soha, n, 2.); im = Image.fromarray(Sahna(l, 1600, 1100, 0).chiz([(x, y, 0, 0, 0, 0) for x, y, *_ in l.joy], (0, .0, .97, l.bal / 2)), "RGBA"); im.crop(im.getbbox()).save(yol)

if __name__ == "__main__":  # alohida jarayon: xotira ish tugagach bo'shaydi
    amal, nom, soha, n, yol = sys.argv[1:6]
    {"variant": variant, "animatsiya": animatsiya, "rasm": rasm}[amal](nom, soha, int(n), yol)
