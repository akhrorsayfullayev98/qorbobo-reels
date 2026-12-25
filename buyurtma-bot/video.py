"""Mijoz logotipi, nomi va tabrigini tayyor videoga qo'yadi."""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BU = Path(__file__).resolve().parent
W, NAVY, RED = 1080, (20, 44, 84), (178, 24, 38)
MONT, LORA = BU / "shrift/Montserrat.ttf", BU / "shrift/Lora-Italic.ttf"

def shrift(yol, olcham, qalin):
    f = ImageFont.truetype(str(yol), olcham); f.set_variation_by_axes([qalin]); return f

def sigdir(qatorlar, yol, olcham, qalin, eng_keng, eng_kichik=22):
    while True:
        f = shrift(yol, olcham, qalin)
        if olcham <= eng_kichik or max(f.getlength(q) for q in qatorlar) <= eng_keng: return f, olcham
        olcham -= 2

def ol(matn, eng_kop, qator_soni=3):
    """Matnni so'z bo'yicha qatorlarga ajratadi."""
    chiq = []
    for bolak in matn.split("\n"):
        q = ""
        for soz in bolak.split():
            if q and len(q) + 1 + len(soz) > eng_kop: chiq.append(q); q = soz
            else: q = f"{q} {soz}".strip()
        if q: chiq.append(q)
    return chiq

def lavha(im, x, y, w, h, r):
    soya = Image.new("RGBA", im.size)
    ImageDraw.Draw(soya).rounded_rectangle((x, y + 8, x + w, y + h + 8), r, fill=(10, 25, 50, 90))
    im.alpha_composite(soya.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(im).rounded_rectangle((x, y, x + w, y + h), r, fill=(255, 255, 255, 238))

def qatlamlar(nom, matn, logo, papka, uch=False):
    """uch=True: logo tayyor 3D lavha (nomi ichida), oq lavha chizilmaydi."""
    H1, ph = 216, 168
    im = Image.new("RGBA", (W, H1)); lg = None
    if uch:
        with Image.open(logo) as l3: im.alpha_composite(l3.convert("RGBA"), ((W - l3.width) // 2, 0))
    else:
        if logo:
            lg = Image.open(logo).convert("RGBA"); quti = lg.getbbox()
            if quti: lg = lg.crop(quti)
            lg.thumbnail((200, 124), Image.LANCZOS)
        joy = (lg.width + 28) if lg else 0
        f, _ = sigdir([nom], MONT, 46, 700, 800 - joy)
        pw = int(80 + joy + f.getlength(nom)); x = (W - pw) // 2
        lavha(im, x, 16, pw, ph, ph // 2)
        if lg: im.alpha_composite(lg, (x + 40, 16 + (ph - lg.height) // 2))
        ImageDraw.Draw(im).text((x + 40 + joy, 16 + ph / 2), nom, font=f, fill=NAVY, anchor="lm")
    q1 = papka / "q1.png"; im.save(q1)
    qat = ol(matn, 26)
    f, o = sigdir(qat, LORA, 60, 600, 820); qadam = int(o * 1.36)
    cw = int(max(f.getlength(q) for q in qat)) + 110; ch = qadam * len(qat) + 64; x = (W - cw) // 2
    im = Image.new("RGBA", (W, ch + 50)); lavha(im, x, 16, cw, ch, 44)
    for k, q in enumerate(qat):
        ImageDraw.Draw(im).text((W / 2, 48 + qadam * (k + .5)), q, font=f, fill=NAVY, anchor="mm")
    q2 = papka / "q2.png"; im.save(q2)
    belgi = Image.new("RGBA", (W, 300)); f = shrift(MONT, 150, 800)
    ImageDraw.Draw(belgi).text((W / 2, 150), "NAMUNA", font=f, fill=(255, 255, 255, 150), anchor="mm", stroke_width=3, stroke_fill=(20, 44, 84, 120))
    q3 = papka / "q3.png"; belgi.save(q3)
    return q1, q2, q3

def yasa(nom, matn, logo, chiqish, papka, namuna, uch=False):
    """namuna=True: kichik, ustida NAMUNA yozuvi bor ko'rish nusxasi."""
    papka = Path(papka); q1, q2, q3 = qatlamlar(nom, matn, logo, papka, uch)
    k = 2 if namuna else 1  # namuna yarim o'lchamli asosda yasaladi, bir necha barobar tez
    if namuna:
        for q in (q1, q2, q3):
            with Image.open(q) as r: r.resize((r.width // 2, r.height // 2), Image.LANCZOS).save(q)
    fil = ("[1]format=rgba,fade=in:st=0.6:d=0.8:alpha=1[a];[2]format=rgba,fade=in:st=39:d=1:alpha=1[b];"
           f"[0][a]overlay=0:{219 // k}:shortest=1[c];[c][b]overlay=0:{421 // k}:shortest=1[d]")
    b = ["nice", "-n", "15", "ffmpeg", "-v", "error", "-y", "-filter_complex_threads", "1", "-threads", "1", "-i", str(BU / ("asos540.mp4" if namuna else "asos.mp4"))]
    for q in (q1, q2): b += ["-loop", "1", "-framerate", "30", "-i", str(q)]
    if namuna:
        b += ["-i", str(q3)]; fil += ";[d][3]overlay=0:450,format=yuv420p[v]"
        kod = ["-crf", "26"]
    else:
        fil += ";[d]format=yuv420p[v]"; kod = ["-crf", "23", "-maxrate", "6M", "-bufsize", "8M"]
    b += ["-filter_complex", fil, "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast", "-threads", "1", "-x264-params", "rc-lookahead=0:mbtree=0:sync-lookahead=0:ref=1:bframes=0", *kod,
          "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(chiqish)]
    subprocess.run(b, check=True, timeout=3000)
