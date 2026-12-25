"""Realistik 3D logotip: emblema va kompaniya nomi haqiqiy material (oltin, xrom, marmar, yog'och, shisha, neon)
ko'rinishida, yorug'lik, aks va soya bilan chiziladi. Bir xil nom va raqam doim bir xil natija beradi."""
import json, math, sys, zlib
from functools import lru_cache
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import logo as asos
SH = Path(__file__).resolve().parent / "shrift"
EN, BO = 900, 216           # yakuniy rasm o'lchami
K = 2                       # shuncha marta katta chizilib, keyin kichraytiriladi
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

@lru_cache(None)
def muhit():
    """Studiya muhiti: aks yo'nalishi bo'yicha yorug'lik (256x256)."""
    v = np.linspace(-1, 1, 256, dtype=F32); x, y = np.meshgrid(v, v); e = -y  # e: yuqoriga
    m = np.interp(e, [-1, -.55, -.12, -.02, .06, .3, .55, .8, 1], [.30, .16, .34, .20, .62, .74, .52, .70, .46]).astype(F32)
    def quti(cx, cy, w, h, k):  # yumshoq chiroq
        return k * np.clip(1.6 - np.maximum(abs(x - cx) / w, abs(e - cy) / h) * 1.6, 0, 1) ** .6
    m += quti(-.42, .55, .34, .2, .55) + quti(.5, .62, .22, .16, .4) + quti(.75, -.3, .1, .35, .25) + quti(-.8, -.1, .08, .4, .2)
    return cv2.GaussianBlur(np.clip(m, 0, 1), (0, 0), 2.2)

def aks(nx, ny, nz):
    rx, ry = 2 * nz * nx, 2 * nz * ny
    return cv2.remap(muhit(), (rx * .5 + .5) * 255, (ry * .5 + .5) * 255, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def shovqin(h, w, k, u):
    r = np.random.default_rng(u); s = np.zeros((h, w), F32); a = 1.
    for i in range(5):
        q = r.random((max(2, int(h / k * 2 ** i)) + 2, max(2, int(w / k * 2 ** i)) + 2)).astype(F32); s += a * cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC); a *= .5
    return (s - s.min()) / (s.max() - s.min())

def marmar(h, w, u):
    y, x = np.mgrid[0:h, 0:w].astype(F32); n = shovqin(h, w, 330, u); n2 = shovqin(h, w, 120, u + 1)
    t = 1 - np.clip(abs(np.sin((x * .7 + y * 1.6) / 190 + n * 9 + n2 * 1.6)) * 3.4, 0, 1); t = cv2.GaussianBlur(t, (0, 0), 1.3) * np.clip(n2 * 1.8 - .4, 0, 1)
    return np.array([246, 244, 241], F32) - (t[..., None] * np.array([108, 104, 98], F32)) - ((1 - n)[..., None] * 24)
def yogoch(h, w, u):
    y, x = np.mgrid[0:h, 0:w].astype(F32); n = shovqin(h, w, 520, u); t = np.random.default_rng(u).random((h, 24)).astype(F32)
    tola = cv2.GaussianBlur(cv2.resize(t, (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), .8)
    d = .5 + .5 * np.sin(y / 9.5 + n * 26 + np.sin(x / 420) * 2); q = np.clip(.62 * d + .38 * tola, 0, 1)[..., None]
    return np.array([66, 34, 17], F32) * (1 - q) + np.array([142, 84, 44], F32) * q
def taralgan(h, w, u, rang):
    t = np.random.default_rng(u).random((h, w)).astype(F32); t = cv2.blur(t, (241, 1)); t = (t - t.mean()) / t.std()
    return np.clip(np.array(rang, F32) * (1 + .13 * t[..., None]), 0, 255)

# ---------- geometriya ----------
def shakl(chiz, h, w):
    im = Image.new("L", (w, h)); chiz(ImageDraw.Draw(im)); return np.asarray(im, F32) / 255

def bort(m, r, tur="yumaloq"):
    """Niqobdan qirrasi r piksel yumaloqlangan sirt normali."""
    d = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE); t = np.clip(d / r, 0, 1)
    z = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * r if tur == "yumaloq" else t * r * .8
    z = cv2.GaussianBlur(z, (0, 0), 2.3)
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8
    n = 1 / np.sqrt(gx * gx + gy * gy + 1); return -gx * n, -gy * n, n

def egri(nx, ny, nz, k=.22):
    """Tekis yuzaga yengil egrilik beradi, shunda unda aks o'zgarib turadi."""
    h, w = nx.shape; y = np.linspace(-1, 1, h, dtype=F32)[:, None]; x = np.linspace(-1, 1, w, dtype=F32)[None]
    nx, ny = nx + x * k * .5, ny + y * k + x * k * .25; n = 1 / np.sqrt(nx * nx + ny * ny + nz * nz); return nx * n, ny * n, nz * n

def boya(kad, rang, a): a = a[..., None]; kad[..., :3] = kad[..., :3] * (1 - a) + rang * a; kad[..., 3:] = kad[..., 3:] * (1 - a) + a
def soya(kad, m, dy, s, k, faqat=None):
    q = cv2.GaussianBlur(cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, dy]]), m.shape[::-1]), (0, 0), s) * k
    boya(kad, np.array([6, 10, 20], F32), q if faqat is None else q * faqat)

def metall(nom, n):
    v = np.clip(aks(*n), 0, 1); return METALL[nom][(v * 511).astype(np.int32)]
def sirli(rang, n, kuch=.5):
    """Yaltiroq bo'yoq, sir yoki plastik."""
    nx, ny, nz = n; dif = np.clip(-.35 * nx - .55 * ny + .76 * nz, 0, 1); f = .06 + .94 * (1 - nz) ** 3
    yal = np.clip(-.42 * nx - .62 * ny + .66 * nz, 0, 1) ** 60
    q = np.asarray(rang, F32) * (.42 + .72 * dif)[..., None] + (aks(*n) ** 2 * (f * .7 + .1) * 255 * kuch * 1.7)[..., None] + (yal * 190 * kuch)[..., None]
    return np.clip(q, 0, 255)

def bort_jism(kad, m, r, sirt, qalin, tomon, faqat=None, tur="yumaloq", soya_k=.5):
    """Bo'rtib turgan jism: soya, yon devor, yoritilgan yuza."""
    soya(kad, m, qalin + 5 * K, 5 * K, soya_k, faqat); soya(kad, m, qalin, 1.6 * K, soya_k * .8, faqat)
    dev = m.copy()
    for i in range(1, int(qalin) + 1): dev = np.maximum(dev, cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, i]]), m.shape[::-1]))
    boya(kad, tomon, dev); n = egri(*bort(m, r, tur)); boya(kad, sirt(n), m)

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

def lavha_chiz(tur, x, y, w, h, i):
    x, y, X, Y = x + i, y + i, x + w - i, y + h - i
    if tur == "qirqma":
        c = 34 * K - i * .6; return lambda d: d.polygon([(x + c, y), (X, y), (X, Y - c), (X - c, Y), (x, Y), (x, y + c)], fill=255)
    if tur == "qiya":
        q = 30 * K; return lambda d: d.polygon([(x + i * .2, y), (X - i * .3, y), (X - q - i * .3, Y), (x + i * .2, Y)], fill=255)
    if tur == "bayroq":
        q = 44 * K; return lambda d: d.polygon([(x, y), (X - q, y), (X - i * .35, (y + Y) / 2), (X - q, Y), (x, Y)], fill=255)
    r = (Y - y) / 2 if tur == "kapsula" else 26 * K - i * .5
    return lambda d: d.rounded_rectangle((x, y, X, Y), r, fill=255)

def emblema_shakl(tur, x, y, r):
    if tur == "doira": return lambda d: d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    if tur == "kvadrat": q = r * .93; return lambda d: d.rounded_rectangle((x - q, y - q, x + q, y + q), r * .34, fill=255)
    if tur == "olti":
        p = [(x + r * 1.06 * math.sin(math.pi / 3 * i), y - r * 1.06 * math.cos(math.pi / 3 * i)) for i in range(6)]; return lambda d: d.polygon(p, fill=255)
    p = [(x - r * .86, y - r * .84), (x, y - r * 1.02), (x + r * .86, y - r * .84)]  # qalqon
    p += [(x + r * .86 * math.cos(t) ** .75, y + r * (.08 + .96 * math.sin(t))) for t in np.linspace(0, math.pi / 2, 24)]
    p += [(x - r * .86 * math.cos(t) ** .75, y + r * (.08 + .96 * math.sin(t))) for t in np.linspace(math.pi / 2, 0, 24)]; return lambda d: d.polygon(p, fill=255)

def chiz(nom, soha, n):
    u = zlib.crc32(asos.soda(nom).encode()); s = USLUB[(u + n) % len(USLUB)]; davr = n // len(USLUB)
    _, belgilar, ranglar, *_ = asos.SOHA.get(soha) or asos.SOHA["boshqa"]
    ozi = tuple(min(255, int(v * 1.25 + 12)) for v in asos.rgb(ranglar[(u + n) % 3])); belgi = chr(asos.BELGI[belgilar[(u // 7 + n) % 3]]); harfli = (u // 3 + n + davr) % 4 == 3
    neon = NEON[(u + n + davr) % 4]; h, w = BO * K, EN * K
    matn = nom.replace("ʻ", "‘").replace("'", "‘").replace("`", "‘").replace("ʼ", "’")
    if s.get("kat"): matn = matn.upper()
    shr = s["sh"] if davr == 0 or any("А" <= c <= "ӿ" for c in matn) else [USLUB[(u + n + 4) % len(USLUB)]["sh"][0]]
    yol = shrift(shr + s["sh"] + KR, matn, 60)
    def yuza(t, m, n_):
        tur = ozi if t[0] == "*" else None
        if tur: return sirli(tur, n_, .6)
        if t[0] == "sir": return sirli(t[1], n_, .5)
        if t[0] == "metall": return metall(t[1], n_)
        r = marmar(h, w, u % 9999) if t[0] == "marmar" else yogoch(h, w, u % 9999) if t[0] == "yogoch" else taralgan(h, w, u % 9999, t[1])
        return sirli(r, n_, .42 if t[0] == "marmar" else .3)
    med_r = 88 * K; lh = 148 * K; ly = 24 * K; lx = 14 * K + int(med_r * .72); cy = ly + lh / 2; mx = 14 * K + med_r
    joy = w - 20 * K - (mx + med_r) - (80 if s["lav"] == "bayroq" else 62) * K
    o, qat = qatorla(matn, yol, joy, lh); f = ImageFont.truetype(yol, o); en = max(f.getbbox(q)[2] - f.getbbox(q)[0] for q in qat)
    lw = int(mx + med_r + 20 * K + en + (64 if s["lav"] == "bayroq" else 46) * K - lx); lw = max(lw, 420 * K); tcx = (mx + med_r + 12 * K + lx + lw - (40 if s["lav"] == "bayroq" else 24) * K) / 2
    kad = np.zeros((h, w, 4), F32)
    # lavha
    Ha = shakl(lambda d: yoz(d, qat, yol, o, tcx, cy), h, w)
    m = shakl(lavha_chiz(s["lav"], lx, ly, lw, lh, 0), h, w); ich = shakl(lavha_chiz(s["lav"], lx, ly, lw, lh, 9 * K), h, w)
    met = lambda t: (lambda n_: sirli(ozi, n_, .7)) if t == "*" else (lambda n_: metall(t, n_))
    qora = lambda t: np.array(ozi, F32) * .35 if t == "*" else METALL[t][70]
    soya(kad, m, 14 * K, 9 * K, .42); bort_jism(kad, m, 6 * K, met(s["hosh"]), 5 * K, qora(s["hosh"]), soya_k=.35)
    boya(kad, yuza(s["yuza"], ich, egri(*bort(ich, 3 * K), k=.3)), ich)
    icki = ich * np.clip(1.15 - cv2.GaussianBlur(cv2.warpAffine(ich, np.float32([[1, 0, 0], [0, 1, 4 * K]]), (w, h)), (0, 0), 4 * K), 0, 1); boya(kad, np.array([4, 6, 14], F32), icki * .55)
    # medalyon
    dr = lambda r: emblema_shakl(s["em"], mx, cy, r)
    M = shakl(dr(med_r), h, w); I = shakl(dr(med_r - 11 * K), h, w)
    soya(kad, M, 8 * K, 8 * K, .45); bort_jism(kad, M, 7 * K, met("xrom" if s["hosh"] == "*" else s["hosh"]), 5 * K, qora("xrom" if s["hosh"] == "*" else s["hosh"]), soya_k=.45)
    nI = bort(I, 26 * K if s["med"][0] in ("*", "metall") else 4 * K); q = yuza(s["med"], I, egri(*nI, k=.3)); boya(kad, q * .9 if s["med"][0] == "metall" else q, I)
    icki = I * np.clip(1.1 - cv2.GaussianBlur(cv2.warpAffine(I, np.float32([[1, 0, 0], [0, 1, 4 * K]]), (w, h)), (0, 0), 4 * K), 0, 1); boya(kad, np.array([4, 6, 14], F32), icki * .6)
    # emblema va yozuv
    def emb(d):
        fi = str(SH / "fa-solid-900.ttf"); t, y_ = belgi, yol
        if harfli: t = asos.harflar(nom, soha).replace("ʻ", "‘"); fi = shrift([Path(yol).name] + KR, t, 60)
        g = ImageFont.truetype(fi, 200); l, a, r, b = g.getbbox(t); g = ImageFont.truetype(fi, int(200 * min(94 * K / (r - l), 86 * K / (b - a)))); l, a, r, b = g.getbbox(t)
        d.text((mx - (l + r) / 2, cy - (a + b) / 2), t, font=g, fill=255)
    Em = shakl(emb, h, w)
    if s["harf"] == "neon":
        for m_, r_ in ((Em, neon), (Ha, NEON[(NEON.index(neon) + 1) % 4])):
            ring = np.clip(cv2.dilate(m_, np.ones((3 * K, 3 * K), np.uint8)) - cv2.erode(m_, np.ones((3 * K, 3 * K), np.uint8)), 0, 1); ring = cv2.GaussianBlur(ring, (0, 0), .8 * K); rg = np.array(r_, F32)
            for s_, k_ in ((18 * K, 1.0), (7 * K, .85), (3 * K, .7)): kad[..., :3] += (cv2.GaussianBlur(ring, (0, 0), s_) * k_ * kad[..., 3])[..., None] * rg
            boya(kad, rg * .35 + 165, np.clip(ring * 1.5, 0, 1)); np.clip(kad, 0, 255, out=kad)
    else:
        em_mat = s["harf"] if s["med"][0] not in ("metall", "*") else ("xrom" if s["med"][0] == "*" else "oltin")
        if s["med"][0] == "metall": bort_jism(kad, Em, 7 * K, lambda n_: sirli((8, 92, 66), n_, .7), 3 * K, np.array([2, 34, 24], F32))
        else: bort_jism(kad, Em, 7 * K, met(em_mat), 4 * K, qora(em_mat))
        q_ = cv2.distanceTransform((Ha > .5).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE); qalin = max(4., float(np.percentile(q_[q_ > 0], 97)))
        yirik = qalin > 5 * K  # yo'g'on harf: tor silliq qirra; ingichka harf: o'rtasigacha qirrali
        bort_jism(kad, Ha, (4 * K if s["harf"] != "*" else 8 * K) if yirik else qalin, met(s["harf"]), 4 * K, qora(s["harf"]), tur="yumaloq" if yirik or s["harf"] == "*" else "qirra")
    a = kad[..., 3:].clip(0, 1); p = np.concatenate([kad[..., :3] / 255 * 1, a], 2)
    p = cv2.resize(np.concatenate([np.clip(p[..., :3], 0, 1) * a, a], 2), (EN, BO), interpolation=cv2.INTER_AREA); al = p[..., 3:]
    p = np.concatenate([np.where(al > 0, p[..., :3] / np.maximum(al, 1e-4), 0), al], 2); im = Image.fromarray((p.clip(0, 1) * 255 + .5).astype(np.uint8), "RGBA")
    l, _, r, _ = im.getbbox(); return im.crop((l, 0, r, BO))

def tanlov(nom, soha, bosh, yol):
    """Uchta variant raqamlab bitta rasmda."""
    W, H = 1080, 820; y, x = np.mgrid[0:H, 0:W].astype(F32); g = 236 - 46 * np.hypot((x - W / 2) / W, (y - H * .4) / H)
    im = Image.fromarray(np.stack([g - 4, g, g + 5], 2).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for i in range(3):
        l = chiz(nom, soha, bosh + i); cy = 145 + i * 262; im.paste(l, (120 + (930 - l.width) // 2, cy - BO // 2), l)
        d.ellipse((30, cy - 32, 94, cy + 32), fill=(20, 44, 84)); asos.yozuv(d, str(i + 1), 62, cy, 30, "white")
    im.save(yol)

if __name__ == "__main__":  # alohida jarayon: xotira ish tugagach bo'shaydi
    amal, nom, soha, n, yol = sys.argv[1:6]
    if amal == "tanlov": tanlov(nom, soha, int(n), yol)
    else: chiz(nom, soha, int(n)).save(yol)
