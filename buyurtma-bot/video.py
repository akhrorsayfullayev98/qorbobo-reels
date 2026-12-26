"""Egasi yuborgan videodan mijozga ko'rsatiladigan NAMUNA nusxasini yasaydi."""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
BU = Path(__file__).resolve().parent
MONT = BU / "shrift/Montserrat.ttf"

def olcham(yol):
    """Kadr eni va bo'yi, burilish belgisi hisobga olingan holda."""
    ust = Path(str(yol) + ".png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(yol), "-frames:v", "1", str(ust)], check=True, timeout=120)
    with Image.open(ust) as r: return r.size

def namunala(kirish, chiqish, papka):
    """Kichik o'lcham va uch qator NAMUNA yozuvi: to'lovsiz ishlatib bo'lmaydi. (eni, bo'yi) qaytaradi."""
    w, h = olcham(kirish); k = min(1, 960 / max(w, h)); w, h = int(w * k) // 2 * 2, int(h * k) // 2 * 2
    im = Image.new("RGBA", (w, h)); f = ImageFont.truetype(str(MONT), max(20, int(w * .14))); f.set_variation_by_axes([800])
    for y in (.2, .5, .8): ImageDraw.Draw(im).text((w / 2, h * y), "NAMUNA", font=f, fill=(255, 255, 255, 140), anchor="mm", stroke_width=2, stroke_fill=(20, 44, 84, 120))
    belgi = Path(papka) / "belgi.png"; im.save(belgi)
    subprocess.run(["nice", "-n", "15", "ffmpeg", "-v", "error", "-y", "-filter_complex_threads", "1", "-threads", "1", "-i", str(kirish), "-i", str(belgi),
                    "-filter_complex", f"[0:v]scale={w}:{h},setsar=1[a];[a][1]overlay=0:0,format=yuv420p[v]", "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-threads", "1",
                    "-crf", "27", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(chiqish)], check=True, timeout=1200)
    return w, h
