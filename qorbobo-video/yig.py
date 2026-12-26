#!/usr/bin/env python3
"""Tabrik videosini yig'adi: 3D logotip tushadi, oltin chang bilan Qorboboga o'tadi (logotip burchakka uchib borib,
aylanib turadi), oxirida logotip markazga qaytadi. OQING.md da tartibi bor.
  yig.py logo                 katta tik logotip animatsiyasini chizadi (logo.mp4)
  yig.py ovoz                 ovoz va musiqani aralashtiradi (mix.wav)
  yig.py                      to'liq video (tayyor.mp4)
  yig.py kadr 230 8.6 9.0     shu soniyalardagi kadrlar (s.jpg)"""
import json, math, os, subprocess, sys
from pathlib import Path
import cv2
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "buyurtma-bot"))
import logo3d as L
F = np.float32; W, H, FPS = 1080, 1920, 25; Q = Path(os.environ.get("ISH", ".")); SOZ = json.loads((Q / "sozlama.json").read_text())
L.TUSH = .95; L.Harakat.yuqori = 1270; MS, NIS = .86, 140
KARTA = SOZ.get("logo"); l = L.Karta(Q / KARTA, 1.5) if KARTA else L.Logo(SOZ["nom"], SOZ["soha"], SOZ["variant"], 1.5); h = L.Harakat(l, 6.2, 2.2); E = len(l.joy) - 1; joy = [(x, y, 0., 0., 0., 0.) for x, y, *_ in l.joy]
ENI = l.eni if KARTA else 2 * max(abs(x) for x, _, t, _ in l.joy if t == "harf") + 120; MS = .86 * min(1.42, max(1., 900 / ENI))  # qisqa nom kadrda kichik qolmaydi
def uzunlik(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout)
# vaqtlar: T1 o'tish boshlanishi, TS Qorbobo gapira boshlashi, T2 qaytish boshlanishi, TB katta logotip aylanishi
QOR = uzunlik(Q / "santa.mp4"); DT = 1.4; T1 = round(h.tola + .06, 2); TS = T1 + .95; T2 = TS + QOR - .44; TB = T2 + DT; JAMI = TB + h.jami - h.tola; N = int(JAMI * FPS); TEZ = int(min(4000, 146000 / JAMI - 170))  # Telegram bot 20 MB gacha oladi
def sil(a, b, t): p = min(1, max(0, (t - a) / (b - a))); return p * p * p * (p * (6 * p - 15) + 10)

# ---------- burchakdagi logotip ----------
VW, VH = 1200, 1320; sah = L.Sahna(l, VW, VH, 0); KX, KY = 900, 142; KICHIK = min(.32 * .86 / MS * min(1.2, MS / .86), 178 / (l.bal * MS * W / 900))  # burchakda bo'yi 178 pikseldan oshmaydi
e0, e1 = h.jism(E, T1)[3], h.jism(E, h.tola)[3]; w0 = L.EMB_TEZ * 1.15; d = (e1 - e0 - w0 * (TB - T1)) % math.pi; WE = w0 + (d - math.pi if d > math.pi / 2 else d) / (TB - T1)  # emblema uzluksiz aylanadi
def burilish(T):
    """Butun son marta to'liq aylanadi, boshi va oxiri silliq."""
    a, b, e = T1 + .3, TB - .3, 1.6; D = b - a; jam = 2 * math.pi * max(1, round((D - e) / 9.6)); w = jam / (D - e); r = min(D, max(0, T - a))
    x = w * r * r / (2 * e) if r < e else w * (r - e / 2) if r < D - e else jam - w * (D - r) ** 2 / (2 * e); return 0. if x < 1e-6 or x > jam - 1e-6 else x % (2 * math.pi)
def logo(T):
    k = sil(T1 + .12, T1 + DT, T) if T < T2 else 1 - sil(T2, TB - .16, T); bur = burilish(T); hol = list(joy); hol[E] = (*joy[E][:3], e0 + WE * (T - T1) - bur, 0., 0.)
    a = sah.chiz(hol, (bur, .12, MS * W / VW, NIS + (l.bal / 2 - NIS) * k)).astype(F) / 255; a[..., :3] *= a[..., 3:]; q = 1 + (KICHIK - 1) * k; w, b = round(VW * q), round(VH * q)
    im = cv2.resize(a, (w, b), interpolation=cv2.INTER_AREA) if q < .999 else a.copy(); im[..., :3] = np.minimum(im[..., :3] * (1 + .25 * k), im[..., 3:])
    return im, round(W / 2 + (KX - W / 2) * k - w / 2), round(H / 2 + (KY - H / 2) * k ** 1.15 - b / 2)
def qoy(kad, im, x, y):
    a, b = max(0, x), max(0, y); c, d = min(W, x + im.shape[1]), min(H, y + im.shape[0]); q = im[b - y:d - y, a - x:c - x]; kad[b:d, a:c] = kad[b:d, a:c] * (1 - q[..., 3:]) + q[..., :3] * 255

# ---------- o'tish: oltin chang va qor to'lqini ----------
rng = np.random.default_rng(7); yy, xx = np.mgrid[0:H:4, 0:W:4].astype(F); hw = (W // 4, H // 4)
nz = sum(cv2.resize(rng.random((n * 2, n)).astype(F), hw, interpolation=cv2.INTER_CUBIC) / i for i, n in ((1, 4), (2, 9), (4, 20))); nz = (nz - nz.min()) / (nz.max() - nz.min())
U = xx / W * .42 + (1 - yy / H) * .58 + .16 * (nz - .5); U = (U - U.min()) / (U.max() - U.min())
P = 900; px, py = rng.random(P) * W, rng.random(P) * H; pv = rng.normal(0, 1, (P, 2)); pr = np.minimum(rng.gamma(2.2, 1.6, P) + 1.5, 12); pt = rng.random(P) * 6.28; qor = rng.random(P) < .42; pu = U[(py / 4).astype(int), (px / 4).astype(int)]
def zarra(r, yulduz):
    c = int(r * (6 if yulduz else 3.2)) + 1; y, x = np.mgrid[-c:c + 1, -c:c + 1].astype(F); g = np.exp(-(x * x + y * y) / (2 * (r * .72) ** 2))
    if yulduz: g = g + .8 * np.exp(-np.abs(x) / (r * 1.5) - np.abs(y) / (r * .22)) + .8 * np.exp(-np.abs(y) / (r * 1.5) - np.abs(x) / (r * .22))
    return np.clip(g * np.clip(1.15 - np.hypot(x, y) / c, 0, 1), 0, 1.3)
ZAR = [zarra(max(1.6, r), b) for r, b in zip(pr, ~qor & (pr > 4))]; OLTIN, OQ = np.array([255, 206, 110], F), np.array([240, 246, 255], F)
def otish(A, B, p, teskari):
    kat = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    u = 1 - U if teskari else U; fr = p * 1.5 - .25; m = np.clip((fr - u) / .13 + .5, 0, 1); m = kat(m * m * (3 - 2 * m)); kad = A * (1 - m) + B * m
    nur = kat(np.exp(-((fr - u) / .05) ** 2) * .62 + np.exp(-((fr - u) / .16) ** 2) * .28) * OLTIN; ya = fr - (1 - pu if teskari else pu); yon = -1 if teskari else 1
    for i in np.nonzero((ya > -.09) & (ya < .42))[0]:
        z = ya[i]; k = min(1, (z + .09) / .09) * max(0, 1 - z / .42) ** 1.3 * (.62 + .38 * math.sin(pt[i] + z * 46)); S = ZAR[i]; n = S.shape[0]
        x = int(px[i] + pv[i, 0] * 210 * z + yon * z * 160 - n / 2); y = int(py[i] + pv[i, 1] * 150 * z + z * z * (900 if qor[i] else 450) - (0 if teskari else z * 220) - n / 2); a, b = max(0, x), max(0, y); c, d = min(W, x + n), min(H, y + n)
        if a < c and b < d: nur[b:d, a:c] += S[b - y:d - y, a - x:c - x, None] * k * 1.1 * (OQ if qor[i] else OLTIN)
    nur *= 1 - sil(.84, 1, p)  # oxirgi uchqunlar uzilib qolmaydi
    return 255 - (255 - np.clip(kad, 0, 255)) * (1 - np.clip(nur / 255, 0, 1))

# ---------- yig'ish ----------
def yozuv(matn):
    """sozlama.json dagi "yozuv": pastdagi kichik belgi, masalan sinov videosi uchun."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(str(L.SH / "Montserrat.ttf"), 34); f.set_variation_by_axes([700]); a, b, c, d = f.getbbox(matn); im = Image.new("RGBA", (c - a + 56, 66)); g = ImageDraw.Draw(im)
    g.rounded_rectangle((0, 0, im.width - 1, 65), 33, fill=(14, 22, 44, 165)); g.text((28 - a, 33), matn, font=f, fill=(255, 255, 255, 235), anchor="lm"); r = np.asarray(im, F) / 255; r[..., :3] *= r[..., 3:]; return r
def oqi(f, vf, ss=0): return subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", str(f), "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=W * H * 3)
def ol(p, oldingi): b = p.stdout.read(W * H * 3); return np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(F) if len(b) == W * H * 3 else oldingi
def video(tanla=None):
    A = oqi(Q / "logo.mp4", "fps=25"); S = oqi(Q / "santa.mp4", f"fps=25,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.35"); B = oqi(Q / "logo.mp4", "fps=25", h.tola); a = sn = b = None; chiq = []
    grad = (1 - SOZ.get("tepa", .28) * np.clip(1 - np.arange(H) / 460, 0, 1) ** 1.2).astype(F)[:, None, None]  # tepasi butun eni bo'ylab yengil quyuqroq: logotip o'qiladi, soya kerak emas
    f = None if tanla else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "25", "-i", "-", "-i", str(Q / "mix.wav"), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-maxrate", f"{TEZ}k", "-bufsize", f"{TEZ}k", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(Q / "tayyor.mp4")], stdin=subprocess.PIPE)
    belgi = yozuv(SOZ["yozuv"]) if SOZ.get("yozuv") else None
    for i in range(N):
        T = i / FPS
        if T < T1 + .44: a = ol(A, a)
        if i == 0: bosh = a.copy()  # bo'sh studiya
        if T >= TS or sn is None: sn = ol(S, sn)
        if T >= TB: b = ol(B, b)
        if tanla and i not in tanla: continue
        if T < T1: k = a
        elif T >= TB: k = b
        else:
            k = sn * grad
            if T < T1 + DT:
                p = (T - T1) / DT; k = cv2.warpAffine(k, cv2.getRotationMatrix2D((W / 2, H * .4), 0, 1 + .05 * (1 - sil(0, 1, p))), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); q = sil(0, .2, p); k = otish(a * (1 - q) + bosh * q, k, p, 0)
            elif T >= T2: p = (T - T2) / DT; q = sil(.84, 1, p); k = otish(k, bosh * (1 - q) + ohir() * q if q else bosh, p, 1)
            im, x, y = logo(T); qoy(k, im, x, y)
        if belgi is not None: k = k.copy(); qoy(k, belgi, (W - belgi.shape[1]) // 2, H - 212)
        o = np.clip(k + .5, 0, 255).astype(np.uint8)
        if tanla: chiq.append(o)
        else: f.stdin.write(o.tobytes())
    if f: f.stdin.close(); assert f.wait() == 0; print("tayyor", round(N / FPS, 2), "s")
    for p in (A, S, B): p.kill()
    return chiq
_oh = []
def ohir():
    """Katta logotip o'z joyida turgan kadr: soyasi va aksi asta paydo bo'ladi."""
    if not _oh: p = oqi(Q / "logo.mp4", "fps=25", h.tola); _oh.append(ol(p, None)); p.kill()
    return _oh[0]

def logo_video():
    s = L.Sahna(l, W, H); f = L.kodla(W, H, FPS, Q / "logo.mp4", 14)
    for i in range(int(h.jami * FPS)): f.stdin.write(s.chiz(*h.kadr(i / FPS, MS, NIS)).tobytes())
    f.stdin.close(); assert f.wait() == 0

def ovoz():
    """musiqa1 boshida, musiqa2 oxirida; gap paytida musiqa pasayadi. thud, uchqun: ovoz effektlari."""
    SR = 48000; n = int(JAMI * SR); v = np.arange(n) / SR
    def o(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(Q / f), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout, F).reshape(-1, 2).copy()
    dar = lambda x: x / np.sqrt((x[np.abs(x).max(1) > .01] ** 2).mean()); m1, m2, s, t, u = dar(o("musiqa1.wav")), dar(o("musiqa2.wav")), dar(o("ovoz.mp3")), o("thud.mp3"), o("uchqun.mp3"); t /= np.abs(t).max(); u /= np.abs(u).max()
    a, f = min(len(m1), 18 * SR), 2 * SR; mus = np.zeros((n, 2), F); w = np.ones(a, F); w[-f:] = np.cos(np.linspace(0, np.pi / 2, f)); mus[:a] += m1[:a] * w[:, None]
    k = n - (a - f); q = m2[-k:] if len(m2) >= k else np.pad(m2, ((k - len(m2), 0), (0, 0))); w = np.ones(len(q), F); w[:f] = np.sin(np.linspace(0, np.pi / 2, f)); mus[a - f:] += q * w[:, None]
    out = mus * np.interp(v, [T1 + .1, TS + .1, T2 - .1, T2 + 1., JAMI - .7, JAMI], [.15, .024, .024, .15, .15, 0])[:, None]
    def qosh(x, vaqt, k): i = max(0, int(vaqt * SR)); out[i:i + len(x)] += x[:n - i] * k
    qosh(s, TS, .13)
    for b, j in zip(h.bosh, l.joy): qosh(t, b + L.TUSH - .285, .10 if j[2] == "harf" else .34)
    for b in (T1, T2): qosh(u, b, .17)
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000", str(Q / "mix.wav")], input=(np.tanh(out * 1.05) / np.tanh(1.05)).astype(F).tobytes(), check=True)

if __name__ == "__main__":
    a = sys.argv[1:]; print("o'tish", T1, "gap", round(TS, 2), "qaytish", round(T2, 2), "logotip", round(TB, 2), "jami", round(JAMI, 2), "| emblema", round(math.degrees(WE), 1), "gradus/s")
    if not a: video()
    elif a[0] == "logo": logo_video()
    elif a[0] == "ovoz": ovoz()
    else:
        w = int(a[1]); c = video({int(float(v) * FPS + 1e-6) for v in a[2:]}); cv2.imwrite(str(Q / "s.jpg"), cv2.cvtColor(np.hstack([cv2.resize(x, (w, w * 16 // 9), interpolation=cv2.INTER_AREA) for x in c]), cv2.COLOR_RGB2BGR), [1, 82])
