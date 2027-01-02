#!/usr/bin/env python3
"""Ovoz + o'zimiz yozgan musiqa + effektlar -> ish/<video>/mix.m4a. Har bir videoning effektlari <video>/effekt.py da."""
import runpy
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
import scipy.signal as sg

BU = Path(__file__).resolve().parent
sys.path.insert(0, str(BU.parent))
import musiqa as M  # noqa: E402

from vaqt import Vaqt  # noqa: E402

NOMI, OVOZ = sys.argv[1], sys.argv[2]
V, ISH = BU / NOMI, BU / "ish" / NOMI
ISH.mkdir(parents=True, exist_ok=True)
T = Vaqt(V)
S, D, SR = T.S, T.dur, 48000
N = int(D * SR)
M.LENGTH = D
rng = np.random.default_rng(sum(map(ord, NOMI)))
t = np.arange(N) / SR


def musiqa():
    bpm = int(rng.integers(102, 114))
    s = M.Score(bpm)
    s.part(0, int(rng.choice([12, 11, 13])), 96, 54, 60); s.part(1, 45, 80, 78, 70); s.part(2, 32, 92, 64, 30); s.part(3, 89, 46, 64, 90)
    yo = [[(60, 64, 67, 71), (57, 60, 64, 67), (53, 57, 60, 64), (55, 59, 62, 65)],
          [(60, 64, 67, 71), (55, 59, 62, 67), (57, 60, 64, 67), (53, 57, 60, 64)],
          [(53, 57, 60, 64), (55, 59, 62, 65), (60, 64, 67, 71), (57, 60, 64, 67)]]
    ch = yo[int(rng.integers(3))]
    bars = int(D * bpm / 60 / 4) + 1
    riff = [[0, None, 2, None, 1, 2, None, 3], [2, None, 1, None, 0, None, 1, 2], [0, 2, None, 1, None, 3, 2, None], [3, None, 2, 1, None, 2, None, 0]]
    for b in range(bars - 1):
        c = ch[b % 4]
        q = riff[(b // 4) % 4 if b % 2 else (b // 2) % 4]
        for j, x in enumerate(q):
            if x is not None:
                s.note(0, c[x] + 12, b * 4 + j * .5 + rng.normal(0, .006), .45, 60 + rng.integers(-6, 7) + (8 if j == 0 else 0))
        for j in (1, 3):
            for k in c[:3]:
                s.note(1, k, b * 4 + j, .3, 46)
        for j, d, o in ((0, 1.2, 0), (1.5, .4, 0), (2.5, .9, 7), (3.5, .4, 0)):
            s.note(2, c[0] - 24 + o, b * 4 + j, d, 70)
        for k in c:
            s.note(3, k, b * 4, 4, 34)
    for j, k in enumerate((60, 64, 67, 72, 76)):
        s.note(0, k + 12, (bars - 1) * 4 + j * .12, 3, 64)
    x = M.hall(M.perform(s), rng, 1.4, .12)[:N]
    x = np.pad(x, ((0, N - len(x)), (0, 0)))
    be = 60 / bpm
    for i in range(int(D / be * 2)):  # sheyker
        a, n = int(i * be / 2 * SR), int(.05 * SR)
        if a + n < N:
            x[a:a + n] += (np.diff(rng.normal(size=n + 1)) * np.exp(-np.arange(n) / SR * 90) * (.010 if i % 2 else .005))[:, None]
    return x / np.sqrt((x ** 2).mean()) * .05


class Fx:
    """effekt.py ishlatadigan tovushlar. Vaqtlar videodagi soniyalarda: fx.S(ovozdagi soniya)."""
    def __init__(self):
        self.S, self.t, self.x = S, t, np.zeros(N)

    def band(self, x, lo, hi):
        f = np.fft.rfft(x)
        h = np.fft.rfftfreq(len(x), 1 / SR)
        return np.fft.irfft(f / (1 + (lo / np.maximum(h, 1)) ** 4) / (1 + (h / hi) ** 4), len(x))

    def shovqin(self, a, b, lo, hi, kuch=.015, fi=.3, fo=.4):  # suv, havo, slosh
        z = self.band(rng.normal(size=N), lo, hi)
        self.x += z / np.sqrt((z ** 2).mean()) * np.clip((t - a) / fi, 0, 1) * np.clip((b - t) / fo, 0, 1) * kuch

    def motor(self, a, b, past=60, tez=250, kuch=.016, davr=2.2):
        ph = 2 * np.pi * np.cumsum(past + (tez - past) * np.clip((t - a) / davr, 0, 1)) / SR
        self.x += (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph)) * np.clip((t - a) / .4, 0, 1) * np.clip((b - t) / .9, 0, 1) * kuch

    def qosh(self, at, z, g):
        a = int(at * SR)
        n = min(len(z), N - a)
        if n > 0:
            self.x[a:a + n] += z[:n] * g

    @staticmethod
    def nota(fs, d, dec):
        q = np.arange(int(d * SR)) / SR
        return sum(np.sin(2 * np.pi * f * q) for f in fs) * np.exp(-q * dec) * np.minimum(q / .003, 1)

    def vish(self, at, d=.5, g=.05):  # bo'lim almashishi
        q = np.arange(int(d * SR)) / SR
        z = self.band(rng.normal(size=len(q)), 300, 2600)
        self.qosh(at, z / np.sqrt((z ** 2).mean()) * np.sin(np.pi * q / d) ** 2, g)

    def chiq(self, at, g=.08):  # qisqa chertki
        q = np.arange(int(.05 * SR)) / SR
        self.qosh(at, rng.normal(size=len(q)) * np.exp(-q * 160) + np.sin(2 * np.pi * 1900 * q) * np.exp(-q * 90), g)

    def togri(self, at):  # yashil belgi
        self.qosh(at, np.concatenate([self.nota((1318,), .09, 12), self.nota((1760, 2637), .5, 8)]), .03)

    def xato(self, at):  # qizil belgi
        self.qosh(at, np.concatenate([self.nota((196, 233), .13, 6), np.zeros(1500), self.nota((165, 196), .28, 7)]), .04)

    def pop(self, at):  # kartochka chiqishi
        self.qosh(at, self.nota((1046, 1568), .35, 11), .03)


def ovoz():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", OVOZ, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a, out, p = np.frombuffer(raw, np.float32), [], 0
    for at, g in T.gaps:
        i = int(at * SR)
        out += [a[p:i], np.zeros(int(g * SR), np.float32)]
        p = i
    out.append(a[p:])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af",
                          "highpass=f=75,acompressor=threshold=-20dB:ratio=2:attack=8:release=120:makeup=1.4", "-f", "f32le", "-"],
                         input=np.concatenate(out).tobytes(), capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.float32)
    return np.pad(v, (0, max(0, N - len(v))))[:N].copy()


v, mus, fx = ovoz(), musiqa(), Fx()
runpy.run_path(str(V / "effekt.py"))["effekt"](fx)
e = np.convolve(np.abs(v), np.ones(2400) / 2400, "same")
faol = e > .02
v *= .13 / np.sqrt((v[faol] ** 2).mean())
al = np.exp(-1 / (.18 * SR))
g = sg.filtfilt([1 - al], [1, -al], np.clip(np.convolve(np.abs(v), np.ones(2400) / 2400, "same") / .02, 0, 1))
mus *= ((1 - .5 * np.clip(g, 0, 1)) * np.clip(t / .4, 0, 1) * np.clip((D - t) / 1.3, 0, 1))[:, None]
m = v[:, None] + mus + fx.x[:, None]
with wave.open(str(ISH / "mix.wav"), "wb") as w:
    w.setparams((2, 2, SR, 0, "NONE", ""))
    w.writeframes((m / max(1, np.abs(m).max()) * 32000).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ISH / "mix.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000",
                "-c:a", "aac", "-b:a", "192k", str(ISH / "mix.m4a")], check=True)
