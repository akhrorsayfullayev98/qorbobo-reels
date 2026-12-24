#!/usr/bin/env python3
"""Bitta yozgi manzara rasmidan tayyor Reels yasaydi: qor yog'ib qishga o'tadi,
pastda kichik Qorbobo 2026 ni 2027 ga almashtiradi, musiqa manzaraga qarab tanlanadi.

  python3 video_yarat.py manzaralar/tog.jpg natija.mp4
  python3 video_yarat.py manzaralar/tog.jpg kadr.png --kadr 1100     (bitta kadr, tekshirish uchun)

Rasm nomiga hayrat, sokin, sehrli yoki bayram so'zi qo'shilsa, musiqa kayfiyati shundan olinadi.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

import musiqa

HERE = Path(__file__).resolve().parent
W, SH, FRAMES = 1080, 1600, 1431


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blur(a, s, sy=None):
    return cv2.GaussianBlur(a.astype(np.float32), (0, 0), s, sigmaY=sy or s)


def load(path, focus=0.5):
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        raise SystemExit(f"Rasm ochilmadi: {path}")
    h, w = img.shape[:2]
    k = max(W / w, SH / h)
    if k > 2.2 and "--majburan" not in sys.argv:
        raise SystemExit(f"Rasm sifati past ({w}x{h}). Kamida 1080x1600 rasm qo'ying.")
    img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LANCZOS4)
    h, w = img.shape[:2]
    x, y = int(np.clip(w * focus - W / 2, 0, w - W)), int((h - SH) * 0.35)
    return img[y : y + SH, x : x + W]


def find_sky(img, rgb, lum):
    small = cv2.resize(img, (W // 4, SH // 4), interpolation=cv2.INTER_AREA)
    f = small[..., ::-1].astype(np.float32) / 255
    l = f @ np.float32([0.299, 0.587, 0.114])
    texture = blur(np.abs(l - blur(l, 3)), 3)
    blueish = f[..., 2] >= f[..., 0] - 0.04
    smooth = (texture < 0.022) & (blueish | (l > 0.72)) & (l > 0.30)
    yy = np.arange(SH // 4)[:, None] / (SH / 4)
    n, lab, stats, _ = cv2.connectedComponentsWithStats((smooth & (yy < 0.75)).astype(np.uint8), 8)
    seed = np.zeros(smooth.shape, bool)
    for i in range(1, n):
        if stats[i, 1] <= 3 and stats[i, 4] > 900:
            seed |= lab == i
    if seed.mean() < 0.02:
        return np.zeros((SH, W), np.float32)
    mask = np.full(smooth.shape, cv2.GC_PR_BGD, np.uint8)
    mask[cv2.dilate(seed.astype(np.uint8), np.ones((9, 9))) > 0] = cv2.GC_PR_FGD
    mask[cv2.erode(seed.astype(np.uint8), np.ones((7, 7))) > 0] = cv2.GC_FGD
    mask[(yy > 0.75)[:, 0]] = cv2.GC_BGD
    far_from_seed = cv2.dilate(seed.astype(np.uint8), np.ones((41, 41))) == 0
    mask[far_from_seed] = cv2.GC_BGD
    cv2.grabCut(small, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    coarse = cv2.resize(((mask == 1) | (mask == 3)).astype(np.float32), (W, SH), interpolation=cv2.INTER_LINEAR)
    # chegarani to'liq o'lchamda aniqlash (guided filter)
    r, eps = 10, 4e-4
    box = lambda a: cv2.blur(a, (2 * r + 1, 2 * r + 1))
    mi, mp = box(lum), box(coarse)
    a = (box(lum * coarse) - mi * mp) / (box(lum * lum) - mi * mi + eps)
    return ss(0.25, 0.75, np.clip(box(a) * lum + box(mp - a * mi), 0, 1)).astype(np.float32)


def find_water(rgb, lum, sky):
    gx, gy = np.abs(cv2.Sobel(lum, cv2.CV_32F, 1, 0)), np.abs(cv2.Sobel(lum, cv2.CV_32F, 0, 1))
    streaks = blur(gy, 28, 14) / (blur(gx, 28, 14) + 0.004)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    bluish = blur(ss(-0.02, 0.10, b - r), 14)
    flat = 1 - ss(0.02, 0.05, blur(np.abs(lum - blur(lum, 4)), 14))
    score = ss(1.35, 2.1, streaks) * ss(0.25, 0.6, bluish) + flat * ss(0.55, 0.9, bluish)
    score *= sky < 0.5
    mask = (score > 0.5).astype(np.uint8)
    mask[: int(SH * 0.30)] = 0
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((41, 61)))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((31, 91)))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    out = np.zeros((SH, W), np.float32)
    for i in range(1, n):
        if stats[i, 4] > 0.03 * W * SH and stats[i, 2] > 0.35 * W:
            out[lab == i] = 1
    return blur(out, 5)


def polygons(shapes):
    mask = np.zeros((SH, W), np.uint8)
    for shape in shapes:
        cv2.fillPoly(mask, [np.int32(np.array(shape, float) * 8)], 255, cv2.LINE_AA, 3)
    return mask.astype(np.float32) / 255


def freeze_maps(rng, lum, rgb, water, snow_line=1548):
    """Muz: qirg'oqdan boshlab qaysi tartibda qotishi va qotgandagi ko'rinishi."""
    zero = np.zeros((SH, W), np.float32)
    if water.max() < 0.5:
        return dict(dep=zero, ice=zero + 9, ir=zero, ig=zero, ib=zero)
    wet = (water > 0.5).astype(np.uint8)
    rows = np.where(wet.any(1))[0]
    top, bottom = rows[0], rows[-1]
    yy = np.repeat(np.arange(SH, dtype=np.float32)[:, None], W, 1)
    depth = np.clip((yy - top) / max(bottom - top, 1), 0, 1)
    # qirg'oqqacha masofa, perspektiva bo'yicha tik yo'nalishda cho'zilgan; pastki qor chizig'i ham qirg'oq
    shore = wet.copy()
    shore[min(bottom, snow_line) :] = 0
    tall = cv2.resize(shore, (W, SH * 3), interpolation=cv2.INTER_NEAREST)
    away = cv2.resize(cv2.distanceTransform(tall, cv2.DIST_L2, 5), (W, SH))
    # naqshlar suv yuzasida yotadi: uzoqda yassi va mayda, yaqinda yirik
    xx = np.repeat(np.arange(W, dtype=np.float32)[None], SH, 0)
    near = 0.10 + 0.90 * depth
    flat = lambda size, squeeze: cv2.remap(
        fbm(rng, size), ((xx - W / 2) * 0.75 / near + W * 3 + 397).astype(np.float32), (5000 - squeeze / near).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    noise = 0.7 * flat(150, 330) + 0.3 * flat(60, 330)
    order = away / max(float(np.percentile(away[wet > 0], 96)), 1)
    order += 0.30 * (noise - 0.5) * ss(0, 0.12, order)
    steps = np.linspace(0, 1, 257)  # muz maydoni bir tekis sekin o'sadi
    order = blur(np.interp(order, np.quantile(order[(shore > 0)], steps), steps).astype(np.float32), 1.5)
    # muz: xira aks, qirov, yupqa yoriqlar, ustida shamol surgan qor
    soft = cv2.GaussianBlur(lum, (0, 0), 5, sigmaY=22)
    base = 0.47 + 0.46 * soft
    frost = flat(34, 330)
    base += 0.08 * (frost - 0.5) + 0.03 * (fbm(rng, 6, 3) - 0.5)
    crack = np.zeros((SH, W), np.uint8)
    for _ in range(16):
        x, y, angle = rng.uniform(0, W), rng.uniform(top, bottom), rng.uniform(-0.35, 0.35) + (np.pi if rng.random() < 0.5 else 0)
        for _ in range(rng.integers(8, 26)):
            scale = 6 + 26 * (y - top) / max(bottom - top, 1)
            nx, ny = x + np.cos(angle) * scale, y + np.sin(angle) * scale * 0.30
            cv2.line(crack, (int(x * 8), int(y * 8)), (int(nx * 8), int(ny * 8)), 255, 1, cv2.LINE_AA, 3)
            x, y, angle = nx, ny, angle + rng.normal(0, 0.28)
    base += 0.10 * crack.astype(np.float32) / 255
    wind = 0.6 * flat(130, 520) + 0.4 * flat(44, 520)
    snow = ss(0.52, 0.74, wind + 0.10 * (fbm(rng, 7, 3) - 0.5)) * 0.72
    ice = [base * k + shift for k, shift in ((0.86, 0.0), (0.97, 0.01), (1.06, 0.03))]
    ice = [c * (1 - snow) + s * (0.93 + 0.07 * frost) * snow for c, s in zip(ice, (0.90, 0.94, 0.985))]
    return dict(dep=depth, ice=order, ir=np.clip(ice[0], 0, 1), ig=np.clip(ice[1], 0, 1), ib=np.clip(ice[2], 0, 1))


def fbm(rng, size, octaves=4):
    out, amp, s = np.zeros((SH, W), np.float32), 1.0, size
    for _ in range(octaves):
        n = rng.random((int(SH / s) + 3, int(W / s) + 3), np.float32)
        out += amp * cv2.resize(n, (W, SH), interpolation=cv2.INTER_CUBIC)
        amp, s = amp * 0.55, max(s / 2, 1.2)
    v = np.sort(out[::4, ::4].ravel())
    return np.interp(out.ravel(), v, np.linspace(0, 1, v.size)).reshape(SH, W).astype(np.float32)


def analyse(img, folder, water_shape=None, dry_shape=(), snow=0.4, wood=0.0, heaven=()):
    rgb = img[..., ::-1].astype(np.float32) / 255
    lum = rgb @ np.float32([0.299, 0.587, 0.114])
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    rng = np.random.default_rng(7)
    sky = np.maximum(find_sky(img, rgb, lum), blur(polygons(heaven), 2))
    if water_shape is None:
        water = find_water(rgb, lum, sky)
    else:  # katalogdagi rasmlarda suv chegarasi qo'lda belgilangan
        water = blur(polygons(water_shape) * (1 - polygons(dry_shape)), 1.2)
        sky = sky * (1 - water)
    land = np.clip(1 - sky - water, 0, 1)
    texture = blur(np.abs(lum - blur(lum, 4)), 9)
    # tekis, yorug' maysa yoki yo'l: qor butunlay yopadi
    ground = ss(0.02, 0.12, blur(g - b, 5)) * ss(0.26, 0.42, blur(lum, 4)) * (1 - ss(0.035, 0.065, texture))
    ground = ground * land * ss(0.25, 0.45, np.arange(SH)[:, None] / SH)
    # qor hamma yerga tushadi: ochiq joyda qalin, chuqur soya to'q qoladi
    part = lambda a, m, s: blur(a * m, s) / (blur(m, s) + 1e-3)
    mean = part(lum, land, 9)
    spread = np.sqrt(np.maximum(part((lum - mean) ** 2, land, 16), 0)) + 0.022
    level = 0.9 - 2.1 * snow
    cover = ss(level - 0.55, level + 0.55, (lum - mean) / spread) * ss(0.05, 0.05 + 0.13 * (1.15 - snow), 0.5 * lum + 0.5 * mean)
    ground = np.maximum(ground, cover * min(1, 0.55 + 0.5 * snow) * land)
    # yog'och, g'isht, bo'yalgan devor: rangi saqlanadi (wood > 0 bo'lsa; aks holda kuzgi daraxtlar sariq qoladi)
    warm = wood * blur(ss(0.10, 0.24, r - g) * ss(0.02, 0.12, r - b), 2.5) * land
    # uzoq tog'lar: ko'kimtir va xira
    far = blur(ss(0.03, 0.14, b - r) * (1 - ss(0.05, 0.09, texture)) * ss(0.30, 0.45, lum), 12) * land
    # osmonga tutash qirralar (tom, tog' cho'qqisi) ustida qor qalinroq
    top_edge = ss(0.14, 0.30, blur(sky, 3) - blur(np.roll(sky, -9, 0), 3)) * land
    yy = np.repeat((np.arange(SH, dtype=np.float32) / SH)[:, None], W, 1)
    # o'rtacha yorug'lik osmon va yerda alohida, chegarada yorug' hoshiya chiqmasin
    around = sky * part(lum, sky, 14) + (1 - sky) * part(lum, 1 - sky, 14)
    maps = dict(
        r=r, g=g, b=b, sky=sky, wat=water, ground=ground, warm=warm, far=far, lb=around,
        onset=0.42 * yy + 0.22 * fbm(rng, 120), fine=fbm(rng, 5, 3), up=top_edge * 0.9,
    )
    maps.update(freeze_maps(rng, lum, rgb, water))
    for name, value in maps.items():
        np.ascontiguousarray(value, dtype=np.float32).tofile(f"{folder}/{name}.f32")
    return maps


def mood_of(path, maps):
    """Rasmga qarab musiqa kayfiyatini tanlaydi."""
    for mood in musiqa.KATALOG:
        if mood in path.stem.lower():
            return mood
    sky, land = maps["sky"], np.clip(1 - maps["sky"] - maps["wat"], 0, 1)
    if maps["warm"][300:].mean() > 0.12:
        return "bayram"  # yog'och, g'isht, tomlar ko'p
    skyline = np.argmax(sky < 0.5, axis=0) / SH
    if sky.mean() > 0.05 and np.percentile(skyline, 95) - np.percentile(skyline, 5) > 0.16:
        return "hayrat"  # osmon chizig'i baland-past: tog'lar
    green = ((maps["g"] >= maps["r"]) & (maps["g"] > maps["b"])) * land
    if green.mean() > 0.45 and sky.mean() < 0.25:
        return "sehrli"
    return "sokin"


def engine():
    binary = HERE / ".dvijok"
    source = HERE / "dvijok.c"
    if not binary.exists() or binary.stat().st_mtime < source.stat().st_mtime:
        subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fopenmp", str(source), "-o", str(binary), "-lm"], check=True)
    return binary


def make(image, output, frame=None, focus=0.5, mood=None, key=None, water=None, dry=(), snow=0.4, wood=0.0, heaven=()):
    binary, assets = engine(), HERE / "aktivlar"
    with tempfile.TemporaryDirectory() as folder:
        maps = analyse(load(image, focus), folder, water, dry, snow, wood, heaven)
        if frame is None:
            mood = mood or mood_of(Path(image), maps)
            print(f"Musiqa: {mood} → {musiqa.choose(mood, key or Path(image).stem, folder + '/musiqa.m4a')}", flush=True)
        fifo = f"{folder}/shaffof"
        os.mkfifo(fifo)
        decode = ["ffmpeg", "-v", "error", "-y", "-i"]
        raw = ["-f", "rawvideo", "-pix_fmt"]
        alpha = subprocess.Popen(decode + [str(assets / "qatlam_shaffof.mp4")] + raw + ["gray", fifo], stderr=subprocess.DEVNULL)
        color = subprocess.Popen(decode + [str(assets / "qatlam_rang.mp4")] + raw + ["rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        command = [str(binary), folder, str(FRAMES), fifo] + ([] if frame is None else [str(frame)])
        render = subprocess.Popen(command, stdin=color.stdout, stdout=subprocess.PIPE)
        color.stdout.close()
        if frame is not None:
            data = render.stdout.read(W * 1920 * 3)
            for process in (render, color, alpha):
                process.kill()
            cv2.imwrite(str(output), np.frombuffer(data, np.uint8).reshape(1920, W, 3)[..., ::-1])
            return
        encode = subprocess.run(
            ["ffmpeg", "-v", "error", "-y", *raw, "rgb24", "-s", f"{W}x1920", "-r", "30", "-i", "-",
             "-i", f"{folder}/musiqa.m4a", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-profile:v", "high",
             "-crf", "15", "-maxrate", "25M", "-bufsize", "50M", "-g", "60", "-pix_fmt", "yuv420p", "-c:a", "copy",
             "-shortest", "-movflags", "+faststart", str(output)],
            stdin=render.stdout,
        )
        render.stdout.close()
        if render.wait() or encode.returncode:
            raise SystemExit("Video yasalmadi.")


if __name__ == "__main__":
    options = [a for a in sys.argv[1:] if a != "--majburan"]
    if len(options) not in (2, 4):
        raise SystemExit(__doc__)
    make(options[0], options[1], int(options[3]) if len(options) == 4 else None)
