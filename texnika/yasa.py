#!/usr/bin/env python3
"""Texnika videosini chizadi va yig'adi.

  python yasa.py <video> kadr 1 8.5 30      shu soniyalardagi kadrlar -> ish/<video>/k_*.jpg
  python yasa.py <video> toliq ovoz.mp3     to'liq video -> ish/<video>/<video>.mp4
"""
import base64
import json
import os
import shutil
import subprocess
import sys
from multiprocessing import Process
from pathlib import Path

from playwright.sync_api import sync_playwright

from vaqt import Vaqt

BU = Path(__file__).resolve().parent
NOMI = sys.argv[1]
V, ISH = BU / NOMI, BU / "ish" / NOMI
T, FPS = Vaqt(V), 30
CH = os.environ.get("HYPERFRAMES_BROWSER_PATH") or shutil.which("google-chrome") or shutil.which("chromium")
SHOT = "t=>{draw(t);return cv.toDataURL('image/jpeg',.93)}"


def html():
    js = (BU / "asos.js").read_text() + (V / "chizma.js").read_text() + (V / "sahna.js").read_text()
    for k, v in (("__GAPS__", T.gaps), ("__DUR__", T.dur), ("__ANK__", T.ank)):
        js = js.replace(k, json.dumps(v))
    f = "".join("@font-face{font-family:Fira;font-weight:%d;src:url(data:font/ttf;base64,%s)}" % (
        w, base64.b64encode((BU / "shrift" / f"FiraSans-{n}.ttf").read_bytes()).decode())
        for w, n in ((600, "SemiBold"), (700, "Bold"), (800, "ExtraBold")))
    return f"<style>{f}body{{margin:0}}</style><canvas id=c></canvas><script>{js}</script>"


def sahifa(p):
    b = p.chromium.launch(executable_path=CH, args=["--no-sandbox"])
    g = b.new_page(viewport={"width": 1080, "height": 1920})
    xato = []
    g.on("pageerror", lambda e: xato.append(str(e)))
    g.set_content(html())
    g.evaluate("Promise.all([600,700,800].map(w=>document.fonts.load(w+' 40px Fira','oʻ')))")
    if xato:
        sys.exit("JS xatosi: " + "; ".join(xato))
    return b, g


def kadr(g, t):
    return base64.b64decode(g.evaluate(SHOT, t).split(",", 1)[1])


def qism(i, a, b):
    tmp = ISH / f"q{i}.tmp.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                           "-vf", "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                           "-threads", "1", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", str(tmp)], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        br, g = sahifa(p)
        for n in range(a, b):
            ff.stdin.write(kadr(g, n / FPS))
        br.close()
    ff.stdin.close()
    if ff.wait() == 0:
        tmp.rename(ISH / f"q{i}.mp4")


if __name__ == "__main__":
    ISH.mkdir(parents=True, exist_ok=True)
    if sys.argv[2] == "kadr":
        with sync_playwright() as p:
            br, g = sahifa(p)
            for t in map(float, sys.argv[3:]):
                (ISH / f"k_{t:05.2f}.jpg").write_bytes(kadr(g, t))
            br.close()
    else:
        for f in ISH.glob("q*.mp4"):
            f.unlink()
        subprocess.run([sys.executable, str(BU / "tovush.py"), NOMI, sys.argv[3]], check=True)
        N, n = round(T.dur * FPS), 2
        ps = [Process(target=qism, args=(i, N * i // n, N * (i + 1) // n)) for i in range(n)]
        [x.start() for x in ps]
        [x.join() for x in ps]
        (ISH / "r.txt").write_text("".join(f"file q{i}.mp4\n" for i in range(n)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(ISH / "r.txt"), "-i", str(ISH / "mix.m4a"),
                        "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", "-shortest", str(ISH / f"{NOMI}.mp4")], check=True)
        print("Tayyor:", ISH / f"{NOMI}.mp4")
