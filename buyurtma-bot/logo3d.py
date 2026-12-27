"""Haqiqiy 3D logotip: har bir harf, tokcha va emblema alohida jism (oltin, xrom, marmar, yog'och, sir, neon),
logo3d.c ularni yorug'lik, aks va soya bilan chizadi. Harflar 21 xil usulda keladi (YOL): tepadan, uzoqdan, yon tomonlardan.
Harflar ustida qor bor, orqada archa va chiroqlar, qor yog'ib turadi, qor va harflar yaltiraydi. Keyin butun logotip aylanib oldi, yoni, orqasi va ustini ko'rsatadi. Bir xil nom va raqam doim bir xil natija beradi."""
import ctypes, gc, math, os, subprocess, sys, zlib
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import logo as asos
SH = Path(__file__).resolve().parent / "shrift"
EN, BO = 900, 500           # logotip maydoni, birlik
F32 = np.float32
VARIANT = asos.VARIANT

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

def notekis(n, qadam, u):
    """0..1 oralig'ida bir o'lchamli silliq notekislik."""
    r = np.random.default_rng(u).random((1, max(4, int(n / qadam) + 3))).astype(F32); return cv2.resize(r, (n, 1), interpolation=cv2.INTER_CUBIC)[0].clip(0, 1)

def tepa_eni(tepa):
    """Har bir yuqori qirra bo'lagining eni: ingichka uchlarda (serif) qor kam bo'ladi."""
    _, bel, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(tepa.astype(np.uint8), np.ones((3, 1), np.uint8)), connectivity=8); return st[bel, cv2.CC_STAT_WIDTH].astype(F32)

def qorla(J2, z, id_, alb, K, r, ZF, u, em=None, sim=False):
    """Jismning yuqoriga qaragan qirralariga do'ppaygan qor qo'yadi. r: qor qalinligi, ZF: jismning old sathi (birlik). sim: chap-o'ngi bir xil.
    Kattalashgan xaritalarni va yaltiraydigan nuqtalarni (jism fazosida) qaytaradi."""
    q2 = 2 * K; ust = int(math.ceil(1.5 * r * K)); J2 = cv2.copyMakeBorder(J2, 2 * ust, 0, 0, 0, cv2.BORDER_CONSTANT); z, id_ = [cv2.copyMakeBorder(a.astype(F32), ust, 0, 0, 0, cv2.BORDER_CONSTANT) for a in (z, id_)]
    alb = cv2.copyMakeBorder(alb.astype(F32), ust, 0, 0, 0, cv2.BORDER_REPLICATE); em = None if em is None else cv2.copyMakeBorder(em, ust, 0, 0, 0, cv2.BORDER_CONSTANT); H2, W2 = J2.shape; f = J2 > .5
    s = cv2.GaussianBlur(J2, (0, 0), max(1., .3 * r * q2)); gx, gy = cv2.Sobel(s, cv2.CV_32F, 1, 0), cv2.Sobel(s, cv2.CV_32F, 0, 1); ny = gy / np.sqrt(gx * gx + gy * gy + 1e-9)
    tepa = f.copy(); tepa[1:] &= ~f[:-1]; oxir = np.maximum.accumulate(np.where(f, np.arange(H2)[:, None], -9999), 0); yy, xx = np.nonzero(tepa)
    bosh = np.where(yy > 0, yy - oxir[np.maximum(yy - 1, 0), xx], 9999); w = np.clip((ny[yy, xx] - .42) / .4, 0, 1); w = w * w * (3 - 2 * w)
    eni = tepa_eni(tepa)[yy, xx]
    n1, n2 = notekis(W2, 13 * q2 / 2, u), notekis(W2, 7 * q2 / 2, u + 1); R = np.minimum(r * q2 * w * (.72 + .5 * n1[xx]) * np.where(bosh < 9000, .66, 1) * np.where(yy > .5 * H2, .55, 1), np.minimum(.2 * bosh, .42 * eni)); q = np.zeros((H2, W2), np.uint8)
    for x, y, R_, c in zip(xx, yy, R, n2[xx]):
        if R_ > .9 * K: cv2.circle(q, (int(x * 16), int((y + (.5 * c * c * 1.6 - .12) * R_) * 16)), int(R_ * 16), 255, -1, cv2.LINE_AA, 4)
    q = np.clip((cv2.GaussianBlur(q.astype(F32) / 255, (0, 0), .16 * r * q2) - .5) * 3 + .5, 0, 1)
    if sim: q = np.maximum(q, q[:, ::-1])
    h, w_ = z.shape; Q = cv2.resize(q, (w_, h), interpolation=cv2.INTER_AREA); gum = 1 - np.clip(ichki(Q) / (.85 * r * K), 0, 1); sh = shovqin(h, w_, 14 * K, u % 9999); sh = (sh + sh[:, ::-1]) / 2 if sim else sh
    zq = np.where(Q > .5, .42 * ZF + np.sqrt(np.clip(1 - gum * gum, 0, 1)) * (.58 * ZF + .5 * r) + (sh - .5) * .2 * r, 0); qor = (Q > .5) & (zq > z - .6); z = np.where(qor, np.maximum(z, zq), z)
    keng = cv2.dilate(qor.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; id_[qor | (keng & (cv2.resize(J2, (w_, h), interpolation=cv2.INTER_AREA) < .5))] = 6
    if em is not None: em = np.ascontiguousarray(np.where(qor[..., None], 0, em).astype(np.uint8))
    rg = np.random.default_rng(u); py, px = np.nonzero(qor & (gum < .75)); nuq = []
    if len(px):
        for i in rg.permutation(len(px))[:60]:  # bir-biridan uzoqroq nuqtalar
            a = ((px[i] / K - w_ / K / 2), (h - py[i]) / K, float(z[py[i], px[i]]) + .5)
            if all(math.hypot(a[0] - b[0], a[1] - b[1]) > 3.2 * r for b in nuq): nuq.append(a)
    return np.maximum(J2, q), z, id_, alb, em, nuq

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
C.jism_och.restype = C.sahna_och.restype = C.sahna_kim.restype = C.sahna_uzoq.restype = ctypes.c_void_p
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
        self.w, self.h, self.pol, self.oyna, self.nuq, self.chiroq = w / K, h / K, pol, oyna, [], []; mat = list(mat); mat[6] = (2, 0, 0)  # 6: qor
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
        self.neon = NEON[(u + n + davr) % 4] if s.get("neon") else None; self.kirish = asos.kirish(nom, n); self.tur = (u // 5 + n // 3) % 2; matn = bosh_harf(nom)
        shr = s["sh"] if davr == 0 or any("А" <= c <= "ӿ" for c in matn) else [USLUB[(u + n + 4) % len(USLUB)]["sh"][0]]
        self.yol = shrift(shr + s["sh"] + KR, matn, 60); qat = qatorla(matn, self.yol, 860, (205, 272, 280)); mr = (100, 88, 74)[len(qat) - 1]; TB = 14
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
            y += bal + .8 * self.qor(bal) + (5 if bal < 70 else 1); self.jism.append(None); self.joy.append((0., y, "tokcha", qi)); y += TB + 3  # tokcha harflar ustidagi qorga o'tiradi
        for i, j in enumerate(self.joy):
            if j[2] == "tokcha": self.jism[i] = self.tokcha(max(kengl[j[3]:j[3] + 2]) + 4, TB)
        self.jism.append(self.emblema(belgi, asos.harflar(nom, soha).replace("ʻ", "‘") if harfli else None, mr)); self.joy.append((0., y - 3, "emblema", len(qat)))
        self.bal = y - 3 + 2 * mr
    def qor(self, bal): return min(11., max(3.2, bal * .085))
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
        dx = ((L + R) / 2 - f.getlength(c) / 2) * bal / (b - t); m, z, id_, alb, em, nuq = qorla(m, z, id_, alb, K, self.qor(bal), float(np.percentile(z[J > .5], 90)), u % 99991, em)
        j = Jism(z, m, id_, alb, mat, K, em, 1, (.16, .26), g / 2 / K); j.nuq = nuq[:3]; return j, dx, past / (2 * K)
    def tokcha(self, en, bal):
        K = self.K; g = int(5 * K); h, w = int(bal * K) + 2 * g, int(en * K) + 2 * g; ch = lambda k: (lambda d: d.rounded_rectangle((g * k, g * k, (w - g) * k - 1, (h - g) * k - 1), 5 * K * k, fill=255))
        J = shakl(ch(1), h, w); alb = np.empty((h, w, 3), F32); alb[:] = self.ozi
        z, id_, em, chiroq = self.qalin() + bort(J, 5 * K, 5), np.zeros((h, w)), np.zeros((h, w, 3), np.uint8), []; n = max(4, round(en / 62)); yq, xq = np.mgrid[0:h, 0:w].astype(F32)
        for i in range(n):  # tokcha bo'ylab archa chiroqlari
            x = (w - 1) / 2 + (i - (n - 1) / 2) * (en - 34) / (n - 1) * K; y = h - 1 - g - 4.2 * K; r = np.hypot(xq - x, yq - y) / (3.5 * K); ich = r < 1; rg = CHIROQ[min(i, n - 1 - i) % len(CHIROQ)]
            z[ich] = (z + 5 * np.sqrt(np.clip(1 - r * r, 0, 1)))[ich] + 1; id_[ich] = 2; alb[ich] = rg; em[ich] = (np.array(rg, F32) * .62 + 40)[None].clip(0, 255); chiroq.append(((x - w / 2) / K, (h - y) / K, self.qalin() + 9, rg))
        m, z, id_, alb, em, nuq = qorla(shakl(ch(2), h * 2, w * 2), z, id_, alb, K, 4.6, self.qalin() + 6, (self.u + int(en)) % 99991, em, True)
        j = Jism(z, m, id_, alb, [self.mt(self.s["hosh"]), (0, 0, 0), (0, 0, .9)] + [(0, 0, 0)] * 4 + [self.yolak()], K, em, -1, (.22, .5), g / K); j.nuq, j.chiroq = nuq[:7], chiroq; return j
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
        past = np.nonzero(M.max(1) > .5)[0][-1]; m, z, id_, alb, em, nuq = qorla(EV(0, 2), z, id_, alb, K, self.qor(mr), 32, self.u % 99991, em, True)
        j = Jism(z, m, id_, alb, mat, K, em, -1, (.16, .16), (S - 1 - past) / K); j.nuq = nuq[:4]; return j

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
        m, z, id_, alb, em, nuq = qorla(ch(2, 0, r), z, id_, alb, K, 9., 36, 7, em, True)
        self.K, self.tur, self.kirish, self.bal = K, 1, 0, b; self.jism = [Jism(z, m, id_, alb, [(1, RAMPA["xrom"], 1), (0, 0, .35)] + [(0, 0, 0)] * 5 + [(.92, .93, .95)], K, em, -1, (.05, .08), g)]; self.jism[0].nuq = nuq[:9]; self.joy = [(0., 0., "emblema", 0)]; self.eni = e

CHIROQ = [(255, 70, 60), (255, 190, 60), (70, 210, 110), (90, 160, 255)]
def manzara():
    """Orqa devor: tungi osmon, ikki yonda xira archalar va chiroqlar. 1 nuqta = 2 birlik."""
    w, h = 1300, 1300; r = np.random.default_rng(27); y, x = np.mgrid[0:h, 0:w].astype(F32); x = (x - w / 2) * 2; y = (h - 1 - y) * 2
    g = np.exp(-(x / 620) ** 2 - ((y - 330) / 560) ** 2)[..., None]; a = np.array([7, 16, 44], F32) + g * np.array([26, 58, 108], F32)
    def doira(im, X, Y, R, rg, k):
        q = np.zeros((h, w), np.uint8); c = (int((X / 2 + w / 2) * 16), int((h - 1 - Y / 2) * 16)); cv2.circle(q, c, int(R * 8), 255, -1, cv2.LINE_AA, 4); cv2.circle(q, c, int(R * 8 * .8), 190, -1, cv2.LINE_AA, 4)
        i = int(R / 2 + 4); u, v = c[0] // 16, c[1] // 16; s = np.s_[max(0, v - i):max(0, v + i), max(0, u - i):max(0, u + i)]; im[s] += (cv2.GaussianBlur(q[s], (0, 0), 1.2).astype(F32) / 255)[..., None] * np.array(rg, F32) * k if q[s].size else 0
    for X, bal, en in ((-560, 760, 210), (585, 660, 190), (-1010, 560, 170), (1020, 700, 200)):
        t = np.clip(1 - y / bal, 0, 1); m = (np.abs(x - X) < en * (t * .82 + .18 * ((t * 5) % 1)) * (y < bal)).astype(F32); m = cv2.GaussianBlur(m, (0, 0), 11)[..., None]; a = a * (1 - .8 * m) + np.array([8, 50, 46], F32) * .8 * m
        for _ in range(26):
            t = math.sqrt(r.random()) * .96 + .03; doira(a, X + (r.random() * 2 - 1) * en * t * .85, max(75, bal * (1 - t)), 13 + r.random() * 13, [(255, 196, 90), (255, 90, 70), (255, 220, 150), (90, 190, 255), (110, 230, 130)][r.integers(5)], .34 + .4 * r.random())
        doira(a, X, bal + 8, 34, (255, 214, 120), .85)
    for _ in range(46):
        X, Y = (r.random() * 2 - 1) * 1250, 260 + r.random() * 2200; doira(a, X, Y, 16 + r.random() * 34, [(120, 170, 255), (255, 200, 120), (200, 220, 255)][r.integers(3)], (.10 + .16 * r.random()) * (.45 if abs(X) < 330 and Y < 700 else 1))
    return np.ascontiguousarray(a.clip(0, 255).astype(np.uint8))

class Yer:
    """Harflar yer ostidan chiqqanda: yoriqlar, ko'tarilgan muz-tuproq plitalari, otilgan bo'laklar. Logotip yig'ilgach yer qor bilan yopiladi."""
    G = 900.; NUR = np.array([-.45, .62, .64]); QOR, MUZ, TUP = np.array([232, 241, 253.]), np.array([128, 172, 226.]), np.array([112, 78, 54.])
    def __init__(self, bz):
        self.b, h, l = bz, bz.h, bz.s.l; self.bosh = None; self.joy = []; self.yop = h.tola - 1.8
        for i, (x, y, tur, q) in enumerate(l.joy):
            j = l.jism[i]; r = np.random.default_rng(900 + i); t = h.bosh[i] + TUSH - h.uch * (1 - YER_KUT); w = j.w * (.43 if tur == "harf" else .4 if tur == "emblema" else .47); S = 30. if tur == "tokcha" else min(48., max(25., .42 * j.h)); cz = 0. if y < 1 else YER_Z
            n = 9 if tur != "tokcha" else 26; a = np.sort((np.arange(n) + r.uniform(-.28, .28, n)) / n * P2); b = 24 + .3 * S  # teshik: cheti notekis ellips
            u = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (.35 if tur == "tokcha" else .7) * (w + .15 * S), np.zeros(n), np.sin(a) * b], 1) * r.uniform(.86, 1.14, (n, 1)); o = np.stack([np.cos(a) * (.35 if tur == "tokcha" else 1), np.zeros(n), np.sin(a)], 1); o /= np.linalg.norm(o, axis=1)[:, None]
            plita = []
            for k in range(n):
                m = (k + 1) % n; L = S * r.uniform(.75, 1.25); old = (o[k] + o[m])[2] / 2  # old: tomoshabinga qaraganlari past ko'tariladi, harfni to'smaydi
                if old > .2: L *= .72
                plita.append((np.array([u[k], u[m], u[m] + o[m] * L * r.uniform(.7, 1.1), u[k] + o[k] * L * r.uniform(.7, 1.1)]), (r.uniform(.3, .48) if old > .2 else r.uniform(.8, 1.2) if old < -.2 else r.uniform(.35, .6)), S * r.uniform(.22, .36), r.uniform(0, .05)))
            P = np.stack([p[0] for p in plita]); d = np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0])[:, 1] < 0; P[d] = P[d][:, [1, 0, 3, 2]]  # usti yuqoriga qarasin
            plita = (P, *(np.array([p[k] for p in plita]) for k in (1, 2, 3))); yoriq = []
            for k in range(9 if tur != "tokcha" else 24):
                f = r.uniform(0, P2); s = np.array([np.sign(math.cos(f)) * abs(math.cos(f)) ** .5 * w, 0, math.sin(f) * b]); d = np.array([math.cos(f), 0, math.sin(f) * .8]); p = [s * .5, s]
                for _ in range(r.integers(3, 6)): d = d + np.array([r.normal(0, .5), 0, r.normal(0, .5)]); d /= np.linalg.norm(d); p.append(p[-1] + d * S * r.uniform(.4, .85))
                yoriq.append(np.array(p))
            bolak = []
            for k in range(9 if tur != "tokcha" else 30):
                f = r.uniform(0, P2); e = S * r.uniform(.12, .3) * np.array([1.2, .8, 1.]) * r.uniform(.7, 1.3, 3); kub = np.array([[a_, b_, c_] for a_ in (-1, 1) for b_ in (-1, 1) for c_ in (-1, 1)]) * e * r.uniform(.5, 1.25, (8, 3)); v = np.array([math.cos(f) * r.uniform(40, 190), r.uniform(260, 600), math.sin(f) * r.uniform(30, 150) + 30])
                p0 = np.array([r.uniform(-1, 1) * w, 2., math.sin(f) * b * .6]); o_ = r.normal(0, 1, 3); bolak.append((kub, p0, v, o_ / np.linalg.norm(o_), r.uniform(4, 11), 2 * v[1] / self.G, float(e.min()) * .75, r.integers(3)))
            sach = [(r.uniform(-1, 1) * w, r.normal(0, 70), r.uniform(160, 640), r.normal(0, 60) + 20, r.uniform(1., 2.7)) for _ in range(26 if tur != "tokcha" else 80)]
            bolak = [np.array([z[k] for z in bolak]) for k in range(8)]; bolak[7] = np.stack([self.TUP * 1.2, self.MUZ, self.QOR])[bolak[7]][:, None].repeat(6, 1); bolak[7][:, 3] = self.QOR
            self.joy.append(dict(t=t, o=np.array([x, 0., cz]), u=u, plita=plita, yoriq=yoriq, bolak=bolak, sach=sach, S=S, kuch=1. if tur == "harf" else 2.2, tayyor=False))
    KUB = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    def jismlar(self, a, Q, asl, cz, **kw):
        """Q: (jism, yuz, 4, 3) nuqtalar, asl: (jism, yuz, 3) ranglar. Kameraga qaragan yuzlarini uzoqdan yaqinga chizadi: harf ortidagilari va oldidagilari alohida."""
        n = np.cross(Q[:, :, 1] - Q[:, :, 0], Q[:, :, 3] - Q[:, :, 0]); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-9; m = Q.mean((1, 2)); uz = np.linalg.norm(m - self.kam, axis=1); kor = ((self.kam - Q.mean(2)) * n).sum(2) > 0
        nur = np.maximum(0, n @ self.NUR); rg = np.clip(asl * (np.where(asl.min(2) > 200, .62, .42) + .62 * nur)[..., None], 0, 255); X, Y = self.b.ekran(Q.reshape(-1, 3)); P = np.stack([X, Y], 1).reshape(*Q.shape[:3], 2); t = np.argsort(-uz)
        for g in (t[m[t, 2] <= cz], t[m[t, 2] > cz]):
            if len(g): self.qoy(a, [(P[i, k], rg[i, k].tolist()) for i in g for k in np.nonzero(kor[i])[0]], float(uz[g].mean()), ekranda=True, **kw)
    def qoy(self, a, yuz, chuq, niqob=None, Zq=None, ekranda=False):
        """Yuzlarni chizadi; oldida jism turgan piksellarga tegmaydi. niqob berilsa, tinch qatlamga yoziladi."""
        if not yuz: return
        P = [p if ekranda else np.stack(self.b.ekran(p), 1) for p, _ in yuz]; H = np.concatenate(P); x0, y0 = np.floor(H.min(0)).astype(int) - 2; x1, y1 = np.ceil(H.max(0)).astype(int) + 3; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(self.b.W, x1), min(self.b.H, y1)
        if x0 >= x1 or y0 >= y1: return
        s = np.s_[y0:y1, x0:x1]; k = a[s].copy(); m = np.zeros(k.shape[:2], np.uint8)
        for q, (_, rg) in zip(P, yuz):
            q = np.round((q - (x0, y0)) * 16).astype(np.int32); cv2.fillPoly(k, [q], rg, cv2.LINE_AA, 4)
            if niqob is not None: cv2.fillPoly(m, [q], 255, cv2.LINE_AA, 4)
        if niqob is None: cv2.copyTo(k, (self.b.s.uzoq[s] > chuq).view(np.uint8), a[s])
        else: a[s] = k; niqob[s] |= m; Zq[s][m > 0] = chuq
    def uz(self, p): return float(np.linalg.norm(p - self.kam))
    def yer(self, a, J, t, **kw):
        """Yerda yotgan qismi: yoriqlar va teshik."""
        g = min(1., max(0., (t + .36) / .44)); o = J["o"]; nur = max(0., 1 - max(0., t + .02) / .3); yo = np.clip(np.array([26, 40, 78.]) * (1 - nur) + np.array([205, 236, 255.]) * nur, 0, 255)
        for p in J["yoriq"]:
            n = g * (len(p) - 1); k = int(n)
            if k < 1: continue
            q = [*p[:k + 1]] + ([p[k] + (p[k + 1] - p[k]) * (n - k)] if k < len(p) - 1 else []); q = np.array(q); d = np.diff(q, axis=0); d = np.vstack([d, d[-1:]]); e = np.stack([-d[:, 2], 0 * d[:, 0], d[:, 0]], 1); e /= np.linalg.norm(e, axis=1)[:, None] + 1e-6
            w = np.linspace(2.6, .3, len(q))[:, None]; self.qoy(a, [(np.vstack([q + e * w, (q - e * w)[::-1]]) + o, tuple(int(v) for v in yo))], self.uz(o + q[-1]) - 6 if q[-1][2] > 0 else self.uz(o + q[-1]), **kw)
        if t > 0:
            k = min(1., t / .1); self.qoy(a, [(J["u"] * k + o, (74, 50, 38)), (J["u"] * np.array([.93, 1, .8]) * k + o + np.array([0, 0, 4.]), (13, 11, 18))], self.uz(o) + 30, **kw)
    def plitalar(self, a, J, t, **kw):
        if t <= 0: return
        P, f, qal, kech = J["plita"]; v = np.maximum(0, t - kech); f = f * np.where(v > 0, .1 + .9 * (1 - np.exp(-16 * v) * np.cos(17 * v)), 0); c, s = np.cos(f)[:, None, None], np.sin(f)[:, None, None]
        o = P[:, 3:4]; k = P[:, 2] - P[:, 3]; k = (k / (np.linalg.norm(k, axis=1)[:, None] + 1e-6))[:, None]; q = P - o; up = np.cross(k, q); up = up * np.where((up[:, 0, 1] + up[:, 1, 1]) > 0, 1, -1)[:, None, None]  # tashqi qirrasi atrofida ko'tariladi
        ust = q * c + up * s + k * (q * k).sum(2)[..., None] * (1 - c) + o + J["o"]; n = np.cross(ust[:, 1] - ust[:, 0], ust[:, 3] - ust[:, 0]); n = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-6); m, past = ust - (n * qal[:, None] * .38)[:, None], ust - (n * qal[:, None])[:, None]; y, r = [past[:, ::-1], ust], [self.TUP, self.QOR]
        for i in range(4): j = (i + 1) % 4; y += [np.stack([ust[:, i], m[:, i], m[:, j], ust[:, j]], 1), np.stack([m[:, i], past[:, i], past[:, j], m[:, j]], 1)]; r += [self.MUZ, self.TUP * 1.15]
        Q = np.stack(y, 1); Q[..., 1] = np.maximum(Q[..., 1], 0); self.jismlar(a, Q, np.broadcast_to(np.array(r), (len(P), 10, 3)), J["o"][2], **kw)
    def bolaklar(self, a, J, t, **kw):
        if t <= 0: return
        kub, p0, v, oq, tez, tl, yot, asl = J["bolak"]; s = np.minimum(t, tl)[:, None]; p = p0 + v * s; p[:, 1] = np.maximum(yot, p[:, 1] - .5 * self.G * s[:, 0] ** 2); q = np.clip((t - tl) / .32, 0, 1); f = tez * (s[:, 0] + .16 * q)  # yerga tushgach bir sakrab, sal sirg'aladi
        p = p + v * [1, 0, 1] * (.1 * (1 - (1 - q) ** 2))[:, None]; p[:, 1] += 56 * q * (1 - q); c, s = np.cos(f)[:, None, None], np.sin(f)[:, None, None]; oq = oq[:, None]
        k = kub * c + np.cross(oq, kub) * s + oq * (kub * oq).sum(2)[..., None] * (1 - c) + (p + J["o"])[:, None]; self.jismlar(a, k[:, self.KUB], asl, J["o"][2], **kw)
    def chiz(self, a, t, hol, kamera):
        b = self.b; _, tik, _, nis = kamera; self.kam = np.array([0, nis + 2700 * sin(tik), 2700 * cos(tik)]); yop = min(1., max(0., (t - self.yop) / .6))
        if yop >= 1: return a
        if self.bosh is None:  # tinch bo'laklar qatlami bo'sh yer ustiga chiziladi
            self.bosh = b.s.chiz([(0, 9e4, 0, 0, 0, 0)] * len(hol), kamera).copy(); a = b.s.chiz(hol, kamera).copy(); self.lay, self.niq, self.Z = self.bosh.copy(), np.zeros((b.H, b.W), np.uint8), np.full((b.H, b.W), 1e9, F32)
        for J in self.joy:  # tinchigan joylar qayta chizilmaydi
            if not J["tayyor"] and (t - J["t"] > 1.75 or t >= self.yop): J["tayyor"] = True; kw = dict(niqob=self.niq, Zq=self.Z); [f(self.lay, J, 9., **kw) for f in (self.yer, self.plitalar, self.bolaklar)]
        if self.niq.any():
            m = (self.niq > 0) & (b.s.uzoq > self.Z); m = m[..., None]
            if yop > 0: np.copyto(a, cv2.addWeighted(self.lay, 1 - yop, a, yop, 0), where=m)
            else: np.copyto(a, self.lay, where=m)
        faol = [J for J in self.joy if not J["tayyor"] and t - J["t"] > -.36]
        for f in (self.yer, self.plitalar, self.bolaklar):
            for J in faol: f(a, J, t - J["t"])
        return a
    def chang(self, a, t):
        """Otilgan qor va muz changi; kadr silkinishini ham qaytaradi."""
        b, sx, sy = self.b, 0., 0.
        for J in self.joy:
            q = t - J["t"]
            if 0 <= q < 1.1:
                P = np.array([(x + vx * q, max(0., vy * q - 420 * q * q), vz * q + 26) for x, vx, vy, vz, _ in J["sach"]]) + J["o"]; X, Y = b.ekran(P)
                for i, (x, y, g) in enumerate(zip(X, Y, J["sach"])):
                    b.qoy(a, b.dog(g[4] * b.o), .9 * (1 - q / 1.1), x, y)
                    if i % 4 == 0 and q < .8: b.qoy(a, b.dog((8 + 2 * (i % 3)) * b.o, (150, 172, 205)), .5 * (1 - q / .8) * min(1, q / .06), x, y * .35 + float(Y.max()) * .65)
            if -.3 < q < .5: k = J["kuch"] * b.o * (.7 * (q + .3) / .3 if q < 0 else 2.6 * math.exp(-8 * q)); sx += k * sin(t * 71 + J["o"][0]); sy += k * cos(t * 83 + J["o"][0])
        return a if abs(sx) + abs(sy) < .15 else cv2.warpAffine(a, np.array([[1, 0, sx], [0, 1, sy]], F32), (b.W, b.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

class Bezak:
    """Kadr ustidagi jonli bezak: yog'ayotgan qor, qor va harflardagi uchqunlar, chiroqlar shu'lasi, harf qo'nganda sachragan qor, yaltirab o'tgan nur."""
    def __init__(self, sah, har):
        self.s, self.h, self.W, self.H = sah, har, sah.W, sah.H; W, H = self.W, self.H; o = self.o = W / 640; r = np.random.default_rng(2027); n = int(105 * (W * H) / (640 * 540) / o ** 2)
        self.q = [(r.random() * W, r.random() * H, *((.9 + r.random() * .8, 26 + r.random() * 16, .5 + .25 * r.random(), 1) if i < n * .62 else (1.7 + r.random() * 1.7, 48 + r.random() * 34, .45 + .4 * r.random(), 0)), r.random() * 6.28) for i in range(n)]
        self.don = {}; self.dog = lambda R, rg=(255, 255, 255): self.nus(("d", round(R * 2) / 2, rg)); y, x = np.mgrid[0:H, 0:W].astype(F32); self.yol = (x + .45 * y) / W; self.faza = [r.random((len(j.nuq) + len(j.chiroq), 2)) for j in sah.l.jism]
        self.sach = [[(r.normal(0, 1), r.random(), r.normal(0, 1), .8 + r.random() * 1.5) for _ in range(12 if t[2] == "harf" else 30)] for t in sah.l.joy]; self.nurlar = [har.tola - .95, har.jami - 1.9]; self.yer = Yer(self) if har.yer else None
    def nus(self, k):
        """Tayyor yorug' dog' yoki yulduzcha, 10 xil yorqinlikda."""
        if k not in self.don:
            tur, R, rg = k; c = int(R * (3 if tur == "d" else 5.5)) + 2; y, x = np.mgrid[-c:c + 1, -c:c + 1].astype(F32); g = np.exp(-(x * x + y * y) / (2 * (R * .75) ** 2))
            if tur == "y": g = g + .22 * np.exp(-(x * x + y * y) / (2 * (R * 1.9) ** 2)) + .85 * np.exp(-abs(x) / (R * 1.35) - (y / (R * .3)) ** 2) + .85 * np.exp(-abs(y) / (R * 1.35) - (x / (R * .3)) ** 2)
            g = (g * np.clip(1.25 - np.hypot(x, y) / c * 1.25, 0, 1) ** .5)[..., None] * np.array(rg, F32); self.don[k] = [(g * (i + 1) / 10).clip(0, 255).astype(np.uint8) for i in range(10)]
        return self.don[k]
    def qoy(self, a, S, k, x, y, orqa=False):
        i = min(9, int(k * 10))
        if i < 0 or k < .04: return
        S = S[i]; n = S.shape[0]; x, y = int(x + .5) - n // 2, int(y + .5) - n // 2; x0, y0, x1, y1 = max(0, x), max(0, y), min(self.W, x + n), min(self.H, y + n)
        if x0 >= x1 or y0 >= y1: return
        S = S[y0 - y:y1 - y, x0 - x:x1 - x]
        if orqa: S = S * (self.s.kim[y0:y1, x0:x1, None] < 0).astype(np.uint8)
        a[y0:y1, x0:x1] = cv2.add(a[y0:y1, x0:x1], np.ascontiguousarray(S))
    def ekran(self, p):
        """Dunyo nuqtalari (n, 3) -> piksel. logo3d.c dagi kamera bilan bir xil."""
        _, tik, m, nis = self.kam; c, s = math.cos(tik), math.sin(tik); q = p - np.array([0, nis + 2700 * s, 2700 * c]); Z = np.maximum(100, -s * q[:, 1] - c * q[:, 2]); f = m * self.W * 3
        return self.W / 2 + q[:, 0] * f / Z, self.H / 2 - (c * q[:, 1] - s * q[:, 2]) * f / Z
    def dunyo(self, j, h, p):
        """Jism nuqtalarini dunyoga o'tkazadi; orqasi o'girilganda orqa tomondagi juftini oladi. Yana old tomoni kameraga qanchalik qaragani."""
        x, y, z, ry, rx, rz = h; B = self.kam[0]; c, s = math.cos, math.sin; G = np.array([[c(B), 0, s(B)], [0, 1, 0], [-s(B), 0, c(B)]])
        M = G @ np.array([[c(rz), -s(rz), 0], [s(rz), c(rz), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, c(rx), -s(rx)], [0, s(rx), c(rx)]]) @ np.array([[c(ry), 0, s(ry)], [0, 1, 0], [-s(ry), 0, c(ry)]])
        if M[2, 2] < 0: p = p * np.array([j.oyna, 1, -1])
        yar = np.array([0, j.h / 2, 0]); return (p - yar) @ M.T + G @ np.array([x, y + j.h / 2 - j.pol, z]), abs(M[2, 2])
    def chiz(self, kad, t, hol, kamera):
        a = kad.copy(); self.kam = kamera; o, W, H = self.o, self.W, self.H; kim = self.s.kim
        if self.yer: a = self.yer.chiz(a, t, hol, kamera)
        for n in self.nurlar:  # logotip ustidan yaltirab o'tadigan nur
            p = (t - n) / .95
            if 0 < p < 1:
                b = np.exp(-((self.yol - (p * 1.75 - .2)) / .045) ** 2) * (kim >= 0) * 105; b = cv2.blur(b.astype(np.uint8), (3, 3)); a = cv2.add(a, cv2.merge([b, b, b]))
        for x, y, r, v, k, orqa, f in self.q: self.qoy(a, self.dog(r * o), k, (x + 13 * o * math.sin(t * .9 + f) + 7 * t * o) % W, (y + v * o * t) % (H + 16 * o) - 8 * o, orqa)
        for i, (j, h) in enumerate(zip(self.s.l.jism, hol)):
            if h[1] > 5e4: continue
            q = t - self.h.bosh[i] - TUSH; n = len(j.nuq)
            if q > -.1 and n + len(j.chiroq):
                p, old = self.dunyo(j, h, np.array(j.nuq + [c[:3] for c in j.chiroq])); X, Y = self.ekran(p); k_ = min(1, old * 2.2)
                for u, (x, y, (f, d)) in enumerate(zip(X, Y, self.faza[i])):
                    if not (0 <= x < W and 0 <= y < H): continue
                    if u < n:
                        k = max(0., math.sin(t * (2.1 + 1.5 * d) + f * 6.28)) ** 9 * k_
                        if k > .05 and kim[int(y), int(x)] in (i, -1): self.qoy(a, self.nus(("y", round((1.5 + 1.1 * d) * o * 2) / 2, (255, 250, 236))), k, x, y)
                    elif kim[int(y), int(x)] == i: self.qoy(a, self.dog(3.4 * o, j.chiroq[u - n][3]), (.42 + .4 * math.sin(t * 3.4 + 2.1 * (u - n))) * k_, x, y)
            if 0 <= q < .75 and self.s.l.joy[i][2] != "emblema":  # qo'nganda tagidan qor sachraydi
                x, y, z = h[:3]; w = j.w * (.46 if n else .4); P = np.array([(x + w * (2 * e - 1) + c * 55 * q, max(1., y + 2 + (60 + 95 * e) * q * (.5 + g / 2) - 210 * q * q), z + 26 + 40 * abs(d) * q) for c, e, d, g in self.sach[i]]); X, Y = self.ekran(P)
                for u, v, g in zip(X, Y, self.sach[i]): self.qoy(a, self.dog(g[3] * o), .8 * (1 - q / .75), u, v)
        return self.yer.chang(a, t) if self.yer else a

class Sahna:
    def __init__(self, logo, W, H, fon=1):
        self.l, self.W, self.H, self.kad = logo, W, H, np.zeros((H, W, 3 if fon else 4), np.uint8); self.s = ctypes.c_void_p(C.sahna_och(W, H, fon))
        for j in logo.jism: C.sahna_qosh(self.s, j.j)
        if fon: self.dv = manzara(); C.sahna_devor(self.s, self.dv.ctypes.data_as(ctypes.c_void_p), self.dv.shape[1], self.dv.shape[0])
        self.uzoq = np.ctypeslib.as_array(ctypes.cast(C.sahna_uzoq(self.s), ctypes.POINTER(ctypes.c_float)), (H, W))  # har pikseldagi jismgacha masofa
        self.kim = np.ctypeslib.as_array(ctypes.cast(C.sahna_kim(self.s), ctypes.POINTER(ctypes.c_short)), (H, W))  # har pikselda qaysi jism ko'ringani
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
# ---------- harflarning 21 xil kelishi ----------
# Har bir usul: (vaqti, tartibi, yo'li). Yo'l: r = 1 dan 0 gacha qolgan masofa, p = 1 - r, T = qaysi tomondan (-1 chap, 1 o'ng), x, y = harfning joyi,
# N = tushish balandligi, h = harf bo'yi; natija: joyidan siljishi va burilishi (dx, dy, z, ry, rx, rz). r = 0 da hammasi nol.
# Tartib: "chap" chapdan o'ngga, "orta" o'rtadan chetga, "chet" chetdan o'rtaga, "har" aralash. Nomlari va guruhlari logo.py dagi KIRISH da.
P2 = 2 * math.pi; sin, cos = math.sin, math.cos
def tush(p): return 1 - p ** 1.9
def uzoq(p, k=1.6):
    """Ufqdagi nuqtadan kattalashib keladi, sal o'tib ketib joyiga o'tiradi; z qaytaradi."""
    e = 1 - p ** k; e = 1 - 1.9 * e ** 3 + .9 * e ** 2; return -2700 * (1 / max(.02, .02 + .98 * e) - 1)
def suzib(p, r, T, x, y, N, h): a = P2 * 1.6 * p + T; return 170 * sin(a) * r ** .8, N * r ** 1.15, 0, .9 * sin(a) * r, .3 * r, -.55 * cos(a) * r
def burama(p, r, T, x, y, N, h): a = T * 2 * P2 * r ** 1.1; return 300 * r * sin(a), N * r ** 1.3, 300 * r * cos(a), a, 0, 0
def yoy(p, r, T, x, y, N, h): o = sin(math.pi * p) * r * r * 1.5; return T * 620 * o, 190 * o, uzoq(p), 0, 0, .9 * T * r ** 1.5
def girdob(p, r, T, x, y, N, h): a = T * 2.5 * P2 * r; R = 560 * r ** 1.2; return R * sin(a), R * (1 - cos(a)) * .7, uzoq(p, 1.3), 0, 0, -a
def ilon(p, r, T, x, y, N, h): a = 1.5 * P2 * p; return T * 560 * sin(a) * r ** .9, 60 * r, uzoq(p, 1.3), T * .9 * cos(a) * r, 0, -T * .6 * cos(a) * r
def portlab(p, r, T, x, y, N, h): return -x * r ** 1.4, 330 * sin(math.pi * min(1, p * 1.1)) * r, uzoq(p, 1.2), P2 * r ** 1.3, -T * P2 * r ** 1.3, 0
def davra(p, r, T, x, y, N, h): a = T * 1.25 * P2 * r ** 1.1; R = 1050 * r ** .9; return R * sin(a), 120 * sin(math.pi * p) * r ** .5, .62 * R * cos(a), a, 0, 0
def turib(p, r, T, x, y, N, h):
    q = min(1, max(0, (p - .55) / .45)); q = 1 - q * q * (3 - 2 * q) if q < 1 else 0; f = math.pi / 2 * q; return T * 1250 * max(0, 1 - p / .7) ** 2, -h / 2 * (1 - cos(f)) + 24 * sin(f), 0, T * .5 * max(0, 1 - p / .7), -f, 0
YER_KUT, YER_Z = .3, 175.  # yer qimirlab turadigan vaqt ulushi; yuqori qatorlar logotip oldidan otilib chiqadi
def yerdan(p, r, T, x, y, N, h):
    """Yer ostidan otilib chiqadi: avval yer qimirlaydi, keyin yorib chiqib havoga sakraydi va joyiga tushadi."""
    if p < YER_KUT: return 0, 9e4, 0, 0, 0, 0
    q = (p - YER_KUT) / (1 - YER_KUT); a = 1 - q; m = -h - 6 - y; k = q * q * (3 - 2 * q)
    if y < 1: return 0, m * a ** 3 + (.75 * h + 34) * 4 * q * a, 0, .5 * T * sin(math.pi * q) * a, .16 * sin(P2 * q) * a, .3 * T * sin(P2 * q) * a
    w = min(1, max(0, (q - .35) / .6)); w = w * w * (3 - 2 * w); return 0, m * a ** 2 + (150 + .3 * y) * 4 * q * a, YER_Z * (1 - w), P2 * a ** 1.4 * min(1, 9 * q), .2 * a, .3 * T * a
def sakrab(p, r): return abs(sin(3 * math.pi * p)) * r ** .6
YOL = [
 (0, "chap", lambda p, r, T, x, y, N, h: (0, N * tush(p), 0, 0, .35 * r, .42 * T * r)),
 (0, "chap", lambda p, r, T, x, y, N, h: (0, N * tush(p), 0, P2 * r ** 1.3, 0, 0)),
 (0, "orta", lambda p, r, T, x, y, N, h: (0, N * tush(p), 0, 0, -P2 * r ** 1.1, 0)),
 (0, "chet", lambda p, r, T, x, y, N, h: (0, N * tush(p), 0, 0, 0, -P2 * T * r ** 1.1)),
 (2.2, "har", suzib),
 (1.6, "chap", burama),
 (0, "har", lambda p, r, T, x, y, N, h: (0, N * tush(p), 0, 0, 0, .25 * T * r)),  # qo'ngach baland sakraydi: SAKRASH
 (1.6, "chap", lambda p, r, T, x, y, N, h: (0, 0, uzoq(p), 2 * P2 * r ** 1.4, 0, 0)),
 (1.65, "chap", yoy),
 (1.9, "har", girdob),
 (1.3, "orta", lambda p, r, T, x, y, N, h: (T * 160 * r, 950 * r ** 1.2, 2300 * r ** 1.6, 0, 1.3 * r, .5 * T * r)),
 (1.9, "chap", ilon),
 (1.5, "orta", portlab),
 (2., "chap", lambda p, r, T, x, y, N, h: (0, 230 * sakrab(p, r), -2700 * (1 / max(.02, .02 + .98 * p ** 1.5) - 1), 0, .3 * sin(6 * math.pi * p) * r, 0)),
 (1.05, "orta", lambda p, r, T, x, y, N, h: (T * 1150 * r ** 2.3, 26 * abs(sin(P2 * 2 * r ** 2.3)), 0, 0, 0, -P2 * T * r ** 2.3)),
 (1.05, "orta", lambda p, r, T, x, y, N, h: (T * 1150 * r ** 2.3, 70 * abs(sin(1.5 * math.pi * p)) * r ** .7, 0, P2 * r ** 2.3, 0, 0)),
 (.95, "orta", lambda p, r, T, x, y, N, h: (T * 1050 * (1 - p ** 1.6), .8 * N * (1 - p ** 1.6), 0, 0, 0, -T * P2 * r ** 1.1)),
 (2.1, "orta", davra),
 (1.6, "orta", turib),
 (1.6, "orta", lambda p, r, T, x, y, N, h: (T * 1200 * r ** 1.25, 210 * sakrab(p, r), 0, 0, 0, -.35 * T * cos(3 * math.pi * p) * r)),
 (1.3, "chap", yerdan),
]
SAKRASH = {6: ((170., .52), (70., .34), (18., .18))}  # qo'ngandan keyingi sakrashlar: balandligi, vaqti
ODDIY = ((30., .24), (7., .13))
class Harakat:
    """Vaqt bo'yicha holat. l.kirish: harflarning kelish usuli (YOL dagi raqam); tokcha va emblema shu guruhga mos keladi: 0 tepadan, 1 uzoqdan, 2 yondan."""
    yuqori = 840  # tushish boshlanadigan balandlik; tik kadrda kattaroq kerak
    def __init__(self, l, davr, tin):
        self.l, self.davr = l, davr; harf = sum(j[2] == "harf" for j in l.joy); uch, tartib, self.yol = YOL[l.kirish]; self.yer = self.yol is yerdan; self.gur = 0 if self.yer else asos.guruh(l.kirish); self.uch = uch or TUSH; self.uch_b = self.uch if self.yer else (TUSH, 1.65, 1.05)[self.gur]
        ora = min(.36, max(.11, 4.4 / max(1, harf))) * (.4 if self.yol is portlab else 1); self.sakrash = SAKRASH.get(l.kirish, ODDIY if self.gur == 0 or l.kirish in (16, 19) else ()); kut = max(0, sum(v for _, v in self.sakrash) - .4)  # sakrab bo'lguncha tokcha kutadi
        t = .15 + max(self.uch, TUSH) - TUSH; self.bosh = [0.] * len(l.joy); self.tomon = [0] * len(l.joy); r = np.random.default_rng(getattr(l, "u", 0))
        for q in range(max(j[3] for j in l.joy) + 1):
            h = [i for i, j in enumerate(l.joy) if j[3] == q and j[2] == "harf"]; m = (len(h) - 1) / 2; n = range(len(h)); tart = {"chap": n, "har": r.permutation(len(h))}.get(tartib); tart = sorted(n, key=lambda i: (abs(i - m) * (1 if tartib == "orta" else -1), i)) if tart is None else tart
            for k, i in enumerate(tart): self.bosh[h[i]] = t + k * ora; self.tomon[h[i]] = -1 if (i < m or (i == m and q % 2)) else 1
            t += len(h) * ora + (kut if h else 0)
            for i, j in enumerate(l.joy):
                if j[3] == q and j[2] != "harf": t += .42 if j[2] == "tokcha" else .25; self.bosh[i] = t; t += .5 + (.7 * max(0, self.uch - 1.05) if j[2] == "tokcha" else 0)
        self.tola = max(self.bosh) + TUSH + .95; self.tolqin = self.tola if l.tur == 0 else None; self.xs = [j[0] for j in l.joy]
        if self.tolqin: self.tola += .75 + 1.0 + .1
        if self.yer: self.tola += 1.35; self.tolqin = self.tolqin and self.tolqin + 1.35  # yer yopilib, kamera pastga qaytib ulguradi
        if not harf: self.tola = self.bosh[0] + TUSH + KARTA_KOR  # yakka lavha yarim aylanib, ikki tomonini ko'rsatib ulguradi
        self.jami = self.tola + davr + tin
    def jism(self, i, t):
        x, y, tur, qat = self.l.joy[i]; q = t - self.bosh[i]; uch = self.uch if tur == "harf" else self.uch_b; u = q + uch - TUSH; kir = self.gur
        if u < 0: return (x, 9e4, 0., 0., 0., 0.)  # navbati kelmagan: soyasi ham tushmaydi
        p = min(1, max(0, u / uch)); b = q - TUSH; T = self.tomon[i] or (1 if qat % 2 else -1); dx = ry = rx = rz = dy = z = 0.; r = 1 - p; s = math.exp(-6.5 * b) if 0 <= b < 1. else 0
        if b >= 0 and (tur == "harf" or kir == 0):
            c = b
            for bal, v in (self.sakrash if tur == "harf" else ODDIY):
                if c < v: dy = bal * 4 * (c / v) * (1 - c / v); break
                c -= v
        if tur == "harf":
            if b < 0: dx, dy, z, ry, rx, rz = self.yol(p, r, T, x, y, self.yuqori - y, self.l.jism[i].h)
            elif kir != 1: rz = .04 * s * T * sin(b * 17); dx = 5 * T * s * sin(b * 17) if kir == 2 else 0
            if self.tolqin and t > self.tolqin:  # to'lqin: harflar birin-ketin o'z o'qida aylanib oladi
                w = min(1, max(0, (t - self.tolqin - .75 * (x + 430) / 860) / 1.0)); w = w * w * w * (w * (6 * w - 15) + 10); ry = P2 * w if 0 < w < 1 else 0.
        elif kir == 1: o = sin(math.pi * p) * r * r * 1.5; z = uzoq(p); dy = 190 * o; rz = 1.1 * r ** 2.6 if tur == "tokcha" else 0
        elif kir == 2: dx = T * (1500 if tur == "tokcha" else 1150) * r ** 2.3 + 5 * T * s * sin(b * 17); dy = 40 * abs(sin(1.5 * math.pi * p)) * r if tur == "emblema" else 0
        else:
            if b < 0 and self.yer: _, dy, z, _, rx, rz = self.yol(p, r, T, x, y, 0, self.l.jism[i].h); rx, rz = (0, .3 * rz) if tur == "tokcha" else (rx, rz)
            elif b < 0: dy = (self.yuqori - y) * tush(p)
            if tur == "tokcha" and not self.yer: rz = .16 * r + .012 * s * sin(b * 16)
        if tur == "emblema":  # kelayotganda sal tezroq, qo'ngach 4 soniya davomida bilinmay sekinlashadi; oxirgi kadrda oldi bilan turadi
            c = max(0., min(1., b / EMB_SEK)); qosh = min(max(q, 0), TUSH) + EMB_SEK * (c / 2 + sin(math.pi * c) / (2 * math.pi)); ry = EMB_TEZ * (t - self.jami + .9 * (qosh - TUSH - EMB_SEK / 2))
        return (x + dx, y + dy, z, ry, rx, rz)
    def kadr(self, t, masshtab, nishon):
        p = min(1, max(0, (t - self.tola) / self.davr)); s = p * p * p * (p * (6 * p - 15) + 10); e = .5 * s + .5 * (p - math.sin(2 * math.pi * p) / (2 * math.pi)); bur = 2 * math.pi * e; ust = math.sin(bur) ** 2
        bur = bur if 0 < p < 1 else 0.; h = [self.jism(i, t) for i in range(len(self.l.joy))]
        h[-1] = (*h[-1][:3], h[-1][3] - bur, *h[-1][4:])  # emblema logotip burilishiga qo'shilmaydi, bir xil sekin tezlikda aylanadi
        tik = .15 * (.5 + .5 * cos(math.pi * min(1, max(0, (t - self.tola + 1.15) / 1.1)))) if self.yer else 0  # yer yorilganda kamera balandroqdan qaraydi
        return h, (bur, .12 + tik + .52 * ust, masshtab, nishon - 12 * ust)

def kodla(W, H, fps, yol, crf, preset="veryfast"):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                             "-c:v", "libx264", "-preset", preset, "-threads", "1", "-x264-params", "rc-lookahead=8:sync-lookahead=0:ref=2:bframes=2", "-crf", str(crf), "-an", "-movflags", "+faststart", str(yol)], stdin=subprocess.PIPE)

def animatsiya(nom, soha, n, yol, W=1080, H=1080, fps=25, K=1.5, masshtab=.86, nishon=212, crf=16, davr=6.6, tin=3.):
    """Harflar navbat bilan tushib joylashadi, keyin logotip hamma tomonini ko'rsatib aylanadi."""
    l = Logo(nom, soha, n, K); h = Harakat(l, davr, tin); s = Sahna(l, W, H); tozala(); f = kodla(W, H, fps, yol, crf); nishon += (l.bal - 430) * .45
    kadrlar(s, h, fps, masshtab, nishon, f)

def kadrlar(s, h, fps, masshtab, nishon, f):
    """Hamma kadrni bezagi bilan chizib, f kodlovchiga uzatadi."""
    b = Bezak(s, h)
    for i in range(int(h.jami * fps)): t = i / fps; k = h.kadr(t, masshtab, nishon); f.stdin.write(b.chiz(s.chiz(*k), t, *k))
    f.stdin.close(); assert f.wait() == 0

def variant(nom, soha, n, yol): animatsiya(nom, soha, n, yol, 1080, 912, 24, 1.5, .82, 206, 18, 5.2, 2.4)

def kadr(nom, soha, n, yol, W=1080, H=912):
    """Yig'ilib bo'lgan logotipning bitta tiniq rasmi: video chizilguncha mijoz variantni ko'rib turadi."""
    l = Logo(nom, soha, n, 1.5); h = Harakat(l, 5.2, 2.4); s = Sahna(l, W, H); t = h.jami - .7; k = h.kadr(t, .82, 206 + (l.bal - 430) * .45); Image.fromarray(Bezak(s, h).chiz(s.chiz(*k), t, *k)).save(yol)

def rasm(nom, soha, n, yol):
    """Shaffof fonli tiniq rasm (videoga qo'yish uchun)."""
    l = Logo(nom, soha, n, 2.); im = Image.fromarray(Sahna(l, 1600, 1100, 0).chiz([(x, y, 0, 0, 0, 0) for x, y, *_ in l.joy], (0, .0, .97, l.bal / 2)), "RGBA"); im.crop(im.getbbox()).save(yol)

if __name__ == "__main__":  # alohida jarayon: xotira ish tugagach bo'shaydi
    amal, nom, soha, n, yol = sys.argv[1:6]
    {"variant": variant, "kadr": kadr, "animatsiya": animatsiya, "rasm": rasm}[amal](nom, soha, int(n), yol)
