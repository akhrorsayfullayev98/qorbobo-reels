#!/usr/bin/env python3
"""Manzaraga mos musiqa tanlaydi. Tartib:
  1. musiqa/<kayfiyat>/ papkasidagi sizning fayllaringiz
  2. Wikimedia Commons'dagi ochiq litsenziyali klassik yozuvlar (KATALOG)
  3. shu dasturning o'zi ijro etadigan eski, mualliflik muddati o'tgan yangi yil kuylari

Kayfiyatlar: hayrat (baland tog'lar), sokin (ko'l, dala), sehrli (o'rmon), bayram (uylar, shahar)
"""
import ctypes
import ctypes.util
import re
import subprocess
import tempfile
import urllib.parse
import urllib.request
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LENGTH = 47.7
SR = 48000
# nomi Commons'dagi fayl nomi, boshi: qaysi soniyadan olinadi
KATALOG = {
    "hayrat": [("Musopen - Morning.ogg", 0)],
    "sokin": [("Gymnopédie no.3.ogg", 0)],
    "sehrli": [("Gymnopédie no.3.ogg", 45)],
    "bayram": [("Auld Lang Syne - U.S. Navy Band.ogg", 0)],
}


# ---------- kuylar: (nota, davomiylik chorakda) ----------
VERSE = [(65, 1.5), (65, .5), (65, 1), (69, 1), (67, 1.5), (65, .5), (67, 1), (69, 1), (65, 1.5), (65, .5), (69, 1), (72, 1),
         (74, 3), (74, 1), (72, 1.5), (69, .5), (69, 1), (65, 1), (67, 1.5), (65, .5), (67, 1), (69, 1), (65, 1.5), (62, .5), (62, 1), (60, 1)]
CHORUS = [(74, 1), (72, 1.5), (69, .5), (69, 1), (65, 1), (67, 1.5), (65, .5), (67, 1), (74, 1), (72, 1.5), (69, .5), (69, 1), (72, 1),
          (74, 3), (74, 1), (72, 1.5), (69, .5), (69, 1), (65, 1), (67, 1.5), (65, .5), (67, 1), (69, 1), (65, 1.5), (62, .5), (62, 1), (60, 1)]
F, C, Dm, Bb, Gm, Am = (53, 57, 60), (52, 55, 60), (50, 57, 65), (46, 53, 62), (43, 55, 58), (45, 52, 60)
CHORDS = [F, C, Dm, Bb, F, C, None, F]  # 7-takt: Bb va C yarmidan


class Score:
    def __init__(self, bpm):
        self.beat, self.events, self.programs = 60 / bpm, [], {}

    def part(self, channel, program, volume, pan=64, reverb=90):
        self.programs[channel] = (program, volume, pan, reverb)

    def note(self, channel, key, start, length, velocity):
        a, b = start * self.beat, (start + length) * self.beat
        self.events += [(a, 1, channel, key, int(np.clip(velocity, 1, 127))), (b, 0, channel, key, 0)]

    def line(self, channel, notes, start, velocity, shift=0, legato=1.0, swell=0):
        t, total = start, sum(d for _, d in notes)
        for key, d in notes:
            accent = 5 if (t - start) % 4 == 0 else 0
            self.note(channel, key + shift, t, d * legato, velocity + accent + swell * (t - start) / total)
            t += d
        return t


def chord_bars(first, chords):
    for i, chord in enumerate(chords):
        if chord is None:
            yield first + 4 * i, 2, Bb
            yield first + 4 * i + 2, 2, C
        else:
            yield first + 4 * i, 4, chord


def grand(rng):
    """Hayratga soladigan: torlilar, valtorna, xor, arfa, litavra. Sekin boshlanib, keng yoyiladi."""
    s = Score(62)
    s.part(0, 49, 96, 54); s.part(1, 48, 80, 78); s.part(2, 60, 84, 44); s.part(3, 52, 74, 64, 110)
    s.part(4, 46, 88, 86); s.part(5, 42, 88, 70); s.part(6, 47, 92, 64); s.part(7, 14, 62, 40, 120); s.part(8, 73, 74, 50)
    bars = list(chord_bars(0, [F, Bb, F])) + list(chord_bars(12, CHORDS))
    for k, (t, d, ch) in enumerate(bars):
        v = 48 + 28 * min(1, t / 36)
        for key in ch:
            s.note(1, key + 12, t, d + .12, v)
            if t >= 24:
                s.note(3, key + 12, t, d + .1, v - 8)
        s.note(5, ch[0] - 12, t, d + .1, v + 12)
        tones = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2] + 12, ch[1] + 24, ch[2] + 12, ch[1] + 12]
        for j in range(int(d * 2)):
            s.note(4, tones[j % 8] + 12, t + j / 2, 1.4, 44 + 14 * min(1, t / 30) + rng.integers(-4, 5))
    s.line(8, [(72, 3), (74, 1), (77, 3), (74, 1), (72, 2)], 1, 58)
    s.note(0, 60, 11, 1, 60)
    s.line(0, VERSE, 12, 66, 0, 1.03, 26)
    s.line(0, VERSE[12:], 24, 62, 12, 1.03, 24)
    s.line(2, [(60, 4), (60, 4), (62, 4), (65, 4), (65, 4), (64, 4), (62, 2), (64, 2)], 12, 54, 0, 1.0, 26)
    for start, n in ((23, 8), (37.5, 20)):
        for j in range(n):
            s.note(6, 46 if start < 30 else 48, start + j / 8, .3, 26 + 58 * j / n)
    s.note(6, 46, 24, 2, 88)
    for key in (65, 69, 72, 77, 81):
        s.note(0, key, 40, 7, 92)
    for ch, keys, v in ((1, (53, 60, 65, 69), 82), (2, (53, 60, 65), 84), (3, (65, 69, 72, 77), 80), (5, (41, 29), 92)):
        for key in keys:
            s.note(ch, key, 40, 7, v)
    s.note(6, 41, 40, 3, 100); s.note(7, 77, 40, 6, 74); s.note(7, 72, 42, 6, 58); s.note(7, 65, 44, 5, 48)
    for j, key in enumerate((41, 48, 53, 57, 60, 65, 69, 72, 77, 81, 84, 89)):
        s.note(4, key, 40 + j / 6, 5, 74)
    return s


def piano(rng):
    """Sokin: yakka fortepiano va zo'rg'a eshitiladigan torlilar."""
    s = Score(62)
    s.part(0, 0, 100, 60); s.part(1, 49, 52, 74, 110); s.part(2, 8, 48, 88, 110)
    bars = list(chord_bars(0, [F, Bb, F])) + list(chord_bars(12, CHORDS))
    for t, d, ch in bars:
        for key in ch:
            s.note(1, key + 12, t, d + .15, 40)
        pattern = [ch[0] - 12, ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1], ch[0]]
        for j in range(int(d * 2)):
            s.note(0, pattern[j % 8], t + j / 2 + rng.normal(0, .008), 2.2 if j == 0 else 1.2, 42 + rng.integers(-4, 5) - 3 * (j % 2))
    s.line(0, [(77, 1.5), (76, .5), (74, 1), (72, 3), (69, 1), (72, 3)], 1, 50)
    s.note(0, 60, 11, 1, 58)
    s.line(0, VERSE, 12, 64, 12, 1.05, 8)
    for j, key in enumerate((41, 53, 60, 65, 69, 77, 81)):
        s.note(0, key, 40 + j * .18, 7, 56 - 2 * j)
    s.line(2, [(84, 1), (81, 1), (77, 1), (89, 3)], 42, 44)
    return s


def music_box(rng):
    """Bayram: qo'ng'iroqcha, arfa, yengil torlilar."""
    s = Score(100)
    s.part(0, 10, 92, 54, 100); s.part(1, 8, 72, 80, 100); s.part(2, 45, 78, 44); s.part(3, 49, 58, 72); s.part(4, 9, 44, 90, 110); s.part(5, 73, 70, 50)
    bars = list(chord_bars(0, [F, C])) + list(chord_bars(8, CHORDS)) + list(chord_bars(40, CHORDS))
    for t, d, ch in bars:
        for j in range(int(d)):
            if j % 2 == 0:
                s.note(2, ch[0], t + j, .4, 66)
            else:
                for key in ch[1:]:
                    s.note(2, key + 12, t + j, .3, 50)
        if t >= 8:
            for key in ch:
                s.note(3, key + 12, t, d + .1, 38 + 16 * min(1, t / 50))
        for j in range(int(d * 2)):
            s.note(1, [ch[0], ch[1], ch[2], ch[1] + 12][j % 4] + 24, t + j / 2, .8, 40 + rng.integers(-3, 4))
    s.note(0, 72, 7, 1, 70)
    s.line(0, VERSE, 8, 74, 12)
    s.note(0, 77, 36, 3, 78)
    s.line(0, CHORUS, 39, 80, 12); s.line(5, CHORUS, 39, 62, 12)
    for key in (65, 77, 81, 84, 89):
        s.note(0, key, 68, 6, 76); s.note(3, key - 12, 68, 6, 56)
    for j in range(8):
        s.note(4, (89, 93, 96, 101)[j % 4], 68 + j / 2, 1, 50 - 3 * j)
    return s


def bells(rng):
    """Sehrli: M. Leontovich, «Shchedryk» (1916) motivi, chelesta va torlilar."""
    s = Score(126)
    s.part(0, 8, 96, 56, 105); s.part(1, 46, 78, 82); s.part(2, 49, 72, 64); s.part(3, 42, 80, 70); s.part(4, 9, 52, 88, 115); s.part(5, 52, 58, 64, 110)
    motif = [(70, 1), (69, .5), (70, .5), (67, 1)]
    bass = [43, 41, 39, 38]
    harmony = [(55, 58, 62), (53, 58, 62), (51, 58, 63), (50, 57, 62)]
    for bar in range(30):
        t, k, v = 3 * bar, bar % 4, 52 + 26 * np.sin(np.pi * bar / 30)
        s.line(0, motif, t, v, 12)
        if bar >= 4:
            s.line(1, motif, t, v - 14, 0)
            s.note(3, bass[k], t, 3.05, v + 4)
        if bar >= 8:
            for key in harmony[k]:
                s.note(2, key + 12, t, 3.05, v - 12)
        if 12 <= bar < 28 and bar % 4 == 0:
            s.line(5, [(74, 3), (72, 3), (70, 3), (69, 3)], t, v - 6)
        if bar >= 16 and bar % 2 == 0:
            s.note(4, 91, t, 2, 46); s.note(4, 86, t + 1.5, 2, 38)
    for ch, keys in ((0, (79, 82, 86)), (1, (43, 55, 62, 67, 70, 74)), (2, (55, 62, 67, 70)), (3, (43, 31))):
        for j, key in enumerate(keys):
            s.note(ch, key, 90 + (j * .25 if ch == 1 else 0), 7, 62)
    return s


OWN = {"hayrat": grand, "sokin": piano, "sehrli": bells, "bayram": music_box}


# ---------- ijro ----------
def soundfont():
    for path in ("/usr/share/sounds/sf2/FluidR3_GM.sf2", "/usr/share/sounds/sf2/default-GM.sf2", "/usr/share/sounds/sf2/TimGM6mb.sf2"):
        if Path(path).exists():
            return path
    raise SystemExit("Tovushlar to'plami yo'q: fluid-soundfont-gm paketini o'rnating.")


def perform(score):
    """Notalarni FluidSynth kutubxonasida ijro etib, stereo massiv qaytaradi."""
    lib = ctypes.CDLL(ctypes.util.find_library("fluidsynth") or "libfluidsynth.so.3")
    for name in ("new_fluid_settings", "new_fluid_synth"):
        getattr(lib, name).restype = ctypes.c_void_p
    vp, ci = ctypes.c_void_p, ctypes.c_int
    settings = vp(lib.new_fluid_settings())
    lib.fluid_settings_setnum(settings, b"synth.sample-rate", ctypes.c_double(SR))
    lib.fluid_settings_setnum(settings, b"synth.gain", ctypes.c_double(0.35))
    lib.fluid_settings_setint(settings, b"synth.polyphony", 512)
    synth = vp(lib.new_fluid_synth(settings))
    if lib.fluid_synth_sfload(synth, soundfont().encode(), 1) < 0:
        raise SystemExit("Tovushlar to'plami ochilmadi.")
    for channel, (program, volume, pan, reverb) in score.programs.items():
        channel += channel >= 9  # 10-kanal zarbli cholg'ular uchun
        lib.fluid_synth_bank_select(synth, channel, 0)
        lib.fluid_synth_program_change(synth, channel, program)
        for control, value in ((7, volume), (10, pan), (91, reverb), (93, 12)):
            lib.fluid_synth_cc(synth, channel, control, value)
    total, position, chunks = int(LENGTH * SR), 0, []

    def run(until):
        nonlocal position
        n = min(until, total) - position
        if n > 0:
            buffer = np.zeros(2 * n, np.float32)
            p = buffer.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
            lib.fluid_synth_write_float(synth, n, p, 0, 2, p, 1, 2)
            chunks.append(buffer.reshape(-1, 2))
            position += n

    for when, on, channel, key, velocity in sorted(score.events, key=lambda e: (e[0], e[1])):
        run(int(max(0, when) * SR))
        channel += channel >= 9
        lib.fluid_synth_noteon(synth, ci(channel), ci(key), ci(velocity)) if on else lib.fluid_synth_noteoff(synth, ci(channel), ci(key))
    run(total)
    lib.delete_fluid_synth(synth)
    lib.delete_fluid_settings(settings)
    return np.concatenate(chunks)


def hall(x, rng, seconds=2.6, wet=0.20):
    """Konsert zali aks-sadosi."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    size = 1 << int(np.ceil(np.log2(len(x) + n)))
    out = x.copy()
    for c in range(2):
        noise = rng.normal(size=n) * np.exp(-t * 6.9 / seconds) * np.minimum(t / 0.02, 1)
        spectrum = np.fft.rfft(noise, size)
        f = np.fft.rfftfreq(size, 1 / SR)
        spectrum *= (f / 180) / np.sqrt(1 + (f / 180) ** 2) / (1 + (f / 4200) ** 2)
        tail = np.fft.irfft(np.fft.rfft(0.7 * x[:, c] + 0.3 * x[:, 1 - c], size) * spectrum, size)[: len(x)]
        out[:, c] += wet * tail * np.abs(x).std() / (tail.std() + 1e-9) * 1.6
    return out


def master(source, start, output):
    """47,7 soniya, ravon boshlanish va tugash. Balandlik bitta koeffitsiyent bilan tenglanadi: musiqaning o'sib borishi saqlanadi."""
    cut = ["ffmpeg", "-hide_banner", "-nostats", "-y", "-ss", str(start), "-i", str(source), "-t", str(LENGTH), "-vn"]
    report = subprocess.run(cut + ["-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    loudness = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", report)[-1])
    gain = float(np.clip(-15 - loudness, -20, 24))
    fade = f"afade=t=in:d=0.6,afade=t=out:st={LENGTH - 2.8}:d=2.8"
    subprocess.run(
        cut + ["-af", f"highpass=f=35,volume={gain:.2f}dB,aresample={SR},alimiter=limit=0.84:attack=8:release=120:level=0,apad=whole_dur={LENGTH},{fade}",
               "-ac", "2", "-c:a", "aac", "-b:a", "320k", str(output)], check=True, capture_output=True)


def compose(mood, output, seed=1):
    rng = np.random.default_rng(seed)
    audio = hall(perform(OWN[mood](rng)), rng)
    with tempfile.NamedTemporaryFile(suffix=".f32") as raw:
        (audio / np.abs(audio).max() * 0.8).astype(np.float32).tofile(raw.name)
        with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw.name, "-c:a", "pcm_s24le", wav.name], check=True)
            master(wav.name, 0, output)


def download(name, folder):
    url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(name)
    request = urllib.request.Request(url, headers={"User-Agent": "qorbobo-reels/1.0 (shaxsiy loyiha)"})
    path = Path(folder) / ("musiqa" + Path(name).suffix)
    with urllib.request.urlopen(request, timeout=60) as response:
        path.write_bytes(response.read())
    return path


def choose(mood, key, output):
    """Musiqani tanlab, tayyor faylga yozadi. Tanlangan narsaning nomini qaytaradi."""
    seed = zlib.crc32(key.encode())
    folder = HERE / "musiqa" / mood
    own_files = sorted(p for p in folder.glob("*") if p.suffix.lower() in (".mp3", ".m4a", ".ogg", ".wav", ".flac")) if folder.is_dir() else []
    if own_files:
        path = own_files[seed % len(own_files)]
        master(path, 0, output)
        return path.name
    options = KATALOG[mood] + [None]
    pick = options[seed % len(options)]
    if pick:
        try:
            with tempfile.TemporaryDirectory() as tmp:
                master(download(pick[0], tmp), pick[1], output)
            return pick[0]
        except (OSError, subprocess.CalledProcessError) as error:
            print(f"Yozuv yuklanmadi ({error}), kuyni dastur o'zi ijro etadi.")
    compose(mood, output, seed)
    return "Shchedryk (dastur ijrosi)" if mood == "sehrli" else "Auld Lang Syne (dastur ijrosi)"


if __name__ == "__main__":
    for name in OWN:
        compose(name, f"/tmp/{name}.m4a")
        print(name)
