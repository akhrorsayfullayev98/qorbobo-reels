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


def fbm(rng, size, octaves=4):
    out, amp, s = np.zeros((SH, W), np.float32), 1.0, size
    for _ in range(octaves):
        n = rng.random((int(SH / s) + 3, int(W / s) + 3), np.float32)
        out += amp * cv2.resize(n, (W, SH), interpolation=cv2.INTER_CUBIC)
        amp, s = amp * 0.55, max(s / 2, 1.2)
    v = np.sort(out[::4, ::4].ravel())
    return np.interp(out.ravel(), v, np.linspace(0, 1, v.size)).reshape(SH, W).astype(np.float32)


def analyse(img, folder):
    rgb = img[..., ::-1].astype(np.float32) / 255
    lum = rgb @ np.float32([0.299, 0.587, 0.114])
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    rng = np.random.default_rng(7)
    sky = find_sky(img, rgb, lum)
    water = find_water(rgb, lum, sky)
    land = np.clip(1 - sky - water, 0, 1)
    texture = blur(np.abs(lum - blur(lum, 4)), 9)
    # tekis, yorug' maysa yoki yo'l: qor butunlay yopadi
    ground = ss(0.02, 0.12, blur(g - b, 5)) * ss(0.26, 0.42, blur(lum, 4)) * (1 - ss(0.035, 0.065, texture))
    ground = ground * land * ss(0.25, 0.45, np.arange(SH)[:, None] / SH)
    # yog'och, g'isht, bo'yalgan devor: rangi saqlanadi
    warm = blur(ss(0.10, 0.24, r - g) * ss(0.02, 0.12, r - b), 2.5) * land
    # uzoq tog'lar: ko'kimtir va xira
    far = blur(ss(0.03, 0.14, b - r) * (1 - ss(0.05, 0.09, texture)) * ss(0.30, 0.45, lum), 12) * land
    # osmonga tutash qirralar (tom, tog' cho'qqisi) ustida qor qalinroq
    top_edge = ss(0.14, 0.30, blur(sky, 3) - blur(np.roll(sky, -9, 0), 3)) * land
    yy = np.repeat((np.arange(SH, dtype=np.float32) / SH)[:, None], W, 1)
    maps = dict(
        r=r, g=g, b=b, sky=sky, wat=water, ground=ground, warm=warm, far=far, lb=blur(lum, 14),
        onset=0.42 * yy + 0.22 * fbm(rng, 120), fine=fbm(rng, 5, 3), up=top_edge * 0.9,
    )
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


def make(image, output, frame=None, focus=0.5, mood=None, key=None):
    binary, assets = engine(), HERE / "aktivlar"
    with tempfile.TemporaryDirectory() as folder:
        maps = analyse(load(image, focus), folder)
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
