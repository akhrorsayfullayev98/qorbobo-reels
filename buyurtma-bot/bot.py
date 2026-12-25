#!/usr/bin/env python3
"""Tabrik videosi buyurtma boti: suhbat, namuna, to'lov tasdig'i, tayyor videoni yuborish.

Sozlamalar (muhit o'zgaruvchilari):
  BOT_TOKEN   BotFather bergan token (maxfiy)
  EGA_ID      egasining Telegram raqami (/id buyrug'i ko'rsatadi)
  KARTA       to'lov ma'lumoti, ixtiyoriy; bo'lmasa, egasi mijozga o'zi yozadi
  NARX        so'mda, standart 150000
  REDIS_URL   buyurtmalar saqlanadigan joy
Tashqi manzil RENDER_EXTERNAL_URL dan olinadi.
"""
import hashlib, html, json, logging, os, queue, re, subprocess, sys, tempfile, threading, time, urllib.error, urllib.request, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import redis
from PIL import Image
import logo as chizma
import video
BU = Path(__file__).resolve().parent
TOKEN = os.environ.get("BOT_TOKEN", "").strip(); EGA = int(os.environ.get("EGA_ID") or 0)
API = os.environ.get("TG_API", "https://api.telegram.org")
NARX = int(os.environ.get("NARX") or 150000); KARTA = os.environ.get("KARTA", "").strip()
SIR = hashlib.sha256(("webhook" + TOKEN).encode()).hexdigest()[:40]
db = redis.from_url(os.environ.get("REDIS_URL", "redis://127.0.0.1:6379"), decode_responses=True)
navbat, rasmlar = queue.Queue(), queue.Queue(); KUN = 86400
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s"); log = logging.getLogger("bot")
PUL = f"{NARX:,}".replace(",", " ") + " so‘m"
Image.MAX_IMAGE_PIXELS = 40_000_000

def tg(usul, fayl=None, **p):
    """Telegram so'rovi. Xato matnida token chiqmaydi."""
    if fayl:
        nom, yol = fayl; ch = uuid.uuid4().hex; tana = b""
        for k, v in p.items():
            v = v if isinstance(v, str) else json.dumps(v)
            tana += f'--{ch}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        tana += f'--{ch}\r\nContent-Disposition: form-data; name="{nom}"; filename="{Path(yol).name}"\r\nContent-Type: {"image/png" if Path(yol).suffix == ".png" else "video/mp4"}\r\n\r\n'.encode()
        tana += Path(yol).read_bytes() + f"\r\n--{ch}--\r\n".encode(); tur = f"multipart/form-data; boundary={ch}"
    else: tana = json.dumps(p).encode(); tur = "application/json"
    # Aloqa uzilsa qayta urinadi. Suhbatda ~15 soniya, video yuboruvchi oqimda ~8 daqiqa.
    sabrli = threading.current_thread().name in ("ishchi", "rassom")
    kutish = (2, 5, 10, 20, 40, 60, 90, 120, 120) if sabrli else (1, 2, 4, 8)
    for urinish, tanaffus in enumerate(kutish + (None,), 1):
        sor = urllib.request.Request(f"{API}/bot{TOKEN}/{usul}", data=tana, headers={"Content-Type": tur})
        try:
            with urllib.request.urlopen(sor, timeout=300 if fayl else 30) as j: return json.load(j)["result"]
        except urllib.error.HTTPError as x:
            matn = x.read()[:300].decode(errors="replace")
            if tanaffus is None or not (x.code == 429 or x.code >= 500): raise RuntimeError(f"{usul}: HTTP {x.code} {matn}") from None
            sabab = f"HTTP {x.code}"
        except urllib.error.URLError as x:  # so'rov yetib bormagan, takrorlash xavfsiz
            if tanaffus is None: raise RuntimeError(f"{usul}: aloqa yo'q ({type(x.reason).__name__})") from None
            sabab = type(x.reason).__name__
        except OSError as x:  # javob kelmadi: faqat ishchi takrorlaydi, video yo'qolgandan ko'ra ikki marta borgani yaxshi
            if tanaffus is None or not sabrli: raise RuntimeError(f"{usul}: javob kelmadi ({type(x).__name__})") from None
            sabab = type(x).__name__
        log.info("%s: %s, %s-urinishdan keyin %s s kutiladi", usul, sabab, urinish, tanaffus); time.sleep(tanaffus)

def yukla(yol):
    for tanaffus in (2, 5, 10, 20, 40, None):
        try:
            with urllib.request.urlopen(f"{API}/file/bot{TOKEN}/{yol}", timeout=60) as r: return r.read(12_000_000)
        except OSError as x:
            if tanaffus is None: raise RuntimeError(f"logotip yuklanmadi ({type(x).__name__})") from None
            time.sleep(tanaffus)

def tugma(*qatorlar): return {"inline_keyboard": [[{"text": t, "callback_data": d} for t, d in q] for q in qatorlar]}
def yoz(chat, matn, tg_=None): return tg("sendMessage", chat_id=chat, text=matn, parse_mode="HTML", **({"reply_markup": tg_} if tg_ else {}))
def ol(chat): return json.loads(db.get(f"h:{chat}") or "{}")
def saqla(chat, h): db.set(f"h:{chat}", json.dumps(h), ex=30 * KUN)
def x(s): return html.escape(str(s))

def egaga(matn, chat, tg_=None, nusxa=None):
    """Egasiga xabar; egasi unga «javob» qilib yozsa, matn mijozga boradi."""
    if not EGA: return log.warning("EGA_ID yo'q")
    for r in [yoz(EGA, matn, tg_)] + ([tg("copyMessage", chat_id=EGA, from_chat_id=chat, message_id=nusxa)] if nusxa else []):
        db.set(f"j:{r['message_id']}", chat, ex=30 * KUN)

SALOM = ("Assalomu alaykum! Men Axrorning <b>avtomatik yordamchisi</b>man (bot).\n\n"
         "Kompaniyangiz uchun Yangi yil tabrik videosi tayyorlayman: qishga aylanadigan manzara, Qorbobo, "
         f"logotip va tabrigingiz bilan, 48 soniya. Logotipingiz bo‘lmasa, nomingizga mos 3D logotipni o‘zim chizib beraman. Video sun’iy intellekt yordamida yaratilgan.\n\n"
         f"Narxi <b>{PUL}</b>. Avval bepul namunani ko‘rasiz, yoqsa keyin to‘laysiz.")
BOSH = tugma([("🎬 Buyurtma berish", "buyurtma")], [("👀 Tayyor videoni ko‘rish", "korish")], [("💬 Axrorga yozish", "odam")])

# «/» yozilganda chiqadigan ro'yxat: (buyruq, izoh, tugma amali)
BUYRUQ = [("start", "Boshlash", None), ("buyurtma", "🎬 Video buyurtma berish", "buyurtma"), ("namuna", "👀 Tayyor videoni ko‘rish", "korish"),
          ("narx", "💰 Narxi va shartlari", None), ("aloqa", "💬 Axrorga yozish", "odam"), ("bekor", "❌ Buyurtmani bekor qilish", None)]

def buyruqlar():
    r = [{"command": k, "description": i} for k, i, _ in BUYRUQ]
    try:
        tg("setMyCommands", commands=r); tg("setChatMenuButton", menu_button={"type": "commands"})
        if EGA: tg("setMyCommands", commands=r + [{"command": "id", "description": "🔢 Telegram raqamim"}], scope={"type": "chat", "chat_id": EGA})
    except RuntimeError as xato: log.warning("buyruqlar ro'yxati qo'yilmadi: %s", xato)

def buyruq(chat, nom):
    q = ol(chat).get("q")
    if nom == "id": return yoz(chat, f"Telegram raqamingiz: <code>{chat}</code>")
    if nom == "narx": return yoz(chat, f"Bitta video narxi <b>{PUL}</b>. Avval bepul namunani ko‘rasiz, yoqsa keyin to‘laysiz. Video 48 soniya, tik formatda.", tugma([("🎬 Buyurtma berish", "buyurtma")]))
    if nom == "bekor":
        if q in ("yasalyapti", "kutish"): return yoz(chat, "Video tayyorlanyapti yoki to‘lov tekshirilyapti, hozir bekor qilib bo‘lmaydi. Axrorga yozing.", tugma([("💬 Axrorga yozish", "odam")]))
        saqla(chat, {"q": "bosh"}); return yoz(chat, "Bekor qilindi. Yangi buyurtma uchun tugmani bosing.", BOSH)
    amal = next((a for k, _, a in BUYRUQ if k == nom), None)
    if amal: return bosildi({"from": {"id": chat}, "data": amal})
    yoz(chat, "Bunday buyruq yo‘q. Mavjudlari:\n\n" + "\n".join(f"/{k} – {i}" for k, i, _ in BUYRUQ))

def namuna_yubor(chat):
    fid = db.get("namuna")
    if fid: tg("sendVideo", chat_id=chat, video=fid)
    else: db.set("namuna", tg("sendVideo", fayl=("video", BU / "namuna.mp4"), chat_id=chat, supports_streaming=True, width=1080, height=1920)["video"]["file_id"])

def tasdiq(chat, h):
    h["q"] = "tasdiq"; saqla(chat, h)
    yoz(chat, f"Tekshirib chiqing:\n\n<b>Nomi:</b> {x(h['nom'])}\n<b>Logotip:</b> {'o‘zingizniki' if h.get('logo') else f"bot chizgani, {h['belgi'] % 3 + 1}-variant" if h.get('belgi') is not None else 'yo‘q'}\n<b>Tabrik:</b>\n{x(h['matn'])}",
        tugma([("✅ To‘g‘ri, namuna tayyorlang", "yasa")], [("✏️ Boshidan kiritish", "buyurtma")]))

def tolov(chat, h):
    h["q"] = "chek"; saqla(chat, h)
    yoz(chat, f"Zo‘r! To‘lov: <b>{PUL}</b>\n\n" + (f"{x(KARTA)}\n\nTo‘lagach, chek rasmini shu yerga yuboring." if KARTA else
        "To‘lov ma’lumotini Axror hozir shu yerga yozadi. To‘lagach, chek rasmini yuboring."))
    egaga(f"💰 <b>{x(h['nom'])}</b> namunani ma’qulladi, {PUL} to‘lashga tayyor." + ("" if KARTA else "\nShu xabarga javob qilib to‘lov ma’lumotini yozing."), chat)

def xabar(m):
    chat = m["chat"]["id"]; matn = (m.get("text") or "").strip(); 
    if m["chat"]["type"] != "private": return
    if matn.startswith("/") and not matn.startswith("/start"): return buyruq(chat, matn[1:].split("@")[0].split()[0].lower() if matn[1:].strip() else "")
    if chat == EGA and m.get("reply_to_message"):
        kim = db.get(f"j:{m['reply_to_message']['message_id']}")
        if kim: tg("copyMessage", chat_id=int(kim), from_chat_id=chat, message_id=m["message_id"]); return yoz(chat, "✓ Mijozga yuborildi")
    h = ol(chat); q = h.get("q")
    if matn.startswith("/start") or not q:
        if q in ("yasalyapti", "chek", "kutish"): return yoz(chat, "Buyurtmangiz jarayonda. Savolingiz bo‘lsa, yozing.", tugma([("💬 Axrorga yozish", "odam")]))
        saqla(chat, {"q": "bosh"}); return yoz(chat, SALOM, BOSH)
    if q == "nom":
        if not 2 <= len(matn) <= 40 or "\n" in matn: return yoz(chat, "Nomni bitta qatorda, 40 harfgacha yozing.")
        h.update(nom=matn, soha=chizma.soha_top(matn), logo=None, belgi=None)
        return logo_taklif(chat, h, 0) if h["soha"] else soha_sora(chat, h)
    if q == "soha" and not (m.get("photo") or m.get("document")): return soha_sora(chat, h)
    if q in ("logo", "soha"):
        d = m.get("document") or {}; f = d if (d.get("mime_type") in ("image/png", "image/jpeg", "image/webp")) else (m.get("photo") or [None])[-1]
        if not f or f.get("file_size", 0) > 10_000_000: return yoz(chat, "Yuqoridagi variantlardan birini tanlang yoki o‘z logotipingizni PNG/JPG qilib yuboring (10 MB gacha).", tugma([("👀 Variantlarni qayta ko‘rsatish", "yana:0")]))
        h.update(logo=f["file_id"], belgi=None, q="matn"); saqla(chat, h); return matn_sora(chat)
    if q == "matn":
        if not 3 <= len(matn) <= 90 or len(video.ol(matn, 26)) > 4: return yoz(chat, "Tabrikni qisqaroq yozing: 90 harfgacha, ko‘pi bilan 4 qator.")
        h["matn"] = matn; return tasdiq(chat, h)
    if q == "chek" and (m.get("photo") or m.get("document")):
        h["q"] = "kutish"; saqla(chat, h)
        egaga(f"🧾 <b>{x(h['nom'])}</b> chek yubordi ({PUL}).\n<b>Bank ilovangizda pul tushganini tekshiring</b>, chek soxta bo‘lishi mumkin.", chat,
              tugma([("✅ Pul tushdi, videoni yubor", f"pul:{chat}:{h['id']}")], [("❌ Pul tushmadi", f"yoq:{chat}:{h['id']}")]), m["message_id"])
        return yoz(chat, "Rahmat! To‘lov tekshirilgach, videoni shu yerga yuboraman.")
    egaga(f"💬 {x(h.get('nom') or m['chat'].get('first_name', 'Mijoz'))} yozdi (javob uchun shu xabarga «Ответить» qiling):", chat, None, m["message_id"])
    if q != "odam": yoz(chat, "Xabaringizni Axrorga yetkazdim, o‘zi javob beradi.", BOSH if q == "bosh" else None)

def soha_sora(chat, h):
    h["q"] = "soha"; saqla(chat, h); t = [(v[0], f"soha:{k}") for k, v in chizma.SOHA.items()]
    yoz(chat, "Nomingizga mos logotip chizib beraman. Faoliyatingiz qaysi?\n\n<i>O‘z logotipingiz bo‘lsa, uni shu yerga rasm qilib yuboring.</i>", tugma(*[t[i:i + 2] for i in range(0, len(t), 2)]))

def logo3d(amal, nom, soha, n, yol):
    subprocess.run(["nice", "-n", "15", sys.executable, str(BU / "logo3d.py"), amal, nom, soha or "boshqa", str(n), str(yol)], check=True, timeout=600)

def logo_taklif(chat, h, bosh):
    """Uchta 3D logotipni alohida oqimda chizdiradi, suhbat to'xtab qolmaydi."""
    h.update(q="logo", bosh=bosh); saqla(chat, h); db.sadd("rasmlar", chat); rasmlar.put(chat)
    yoz(chat, f"🎨 <b>{x(h['nom'])}</b> uchun uchta 3D logotip chizyapman, yarim daqiqacha kuting...")

def rassom():
    while True:
        chat = rasmlar.get(); h = ol(chat)
        try:
            if h.get("q") != "logo" or not rasmlar.empty() and chat in list(rasmlar.queue): continue
            bosh = h.get("bosh", 0)
            with tempfile.TemporaryDirectory() as p:
                yol = Path(p) / "logotiplar.png"; b = time.time(); logo3d("tanlov", h["nom"], h.get("soha"), bosh, yol); log.info("logotiplar chizildi: %.0f s", time.time() - b)
                y = ol(chat)
                if y.get("q") != "logo" or (y.get("nom"), y.get("soha"), y.get("bosh")) != (h["nom"], h.get("soha"), h.get("bosh")): continue  # mijoz boshqasiga o'tgan
                tg("sendPhoto", fayl=("photo", yol), chat_id=chat, parse_mode="HTML",
                   caption="Qaysi biri yoqdi? Uslub, rang va shrift har safar boshqacha chiqadi.\n\n<i>O‘z logotipingiz bo‘lsa, uni shu yerga rasm qilib yuboring.</i>",
                   reply_markup=tugma([(f"{i + 1}️⃣", f"belgi:{bosh + i}") for i in range(3)], [("🔄 Boshqa variantlar", f"yana:{(bosh + 3) % 18}")],
                                      [("🏷 Sohani almashtirish", "sohalar"), ("Logotipsiz", "logosiz")]))
        except Exception:
            log.exception("logotip chizilmadi")
            try: yoz(chat, "Logotip chizishda nosozlik chiqdi.", tugma([("🔁 Qayta urinish", f"yana:{h.get('bosh', 0)}")], [("Logotipsiz davom etish", "logosiz")]))
            except Exception: log.exception("xabar ketmadi")
        finally: db.srem("rasmlar", chat)

def matn_sora(chat): yoz(chat, "<b>Tabrik matnini</b> yozing, 90 harfgacha. Masalan:\n\n<i>Aziz mehmonlarimiz! 2027-yil sizga quvonch va omad olib kelsin</i>",
                         tugma([("Shu matnni ishlatish", "tayyormatn")]))

def bosildi(c):
    d = c.get("data", ""); kim = c["from"]["id"]
    if c.get("id"):  # buyruq orqali chaqirilganda tugma bo'lmaydi
        try: tg("answerCallbackQuery", callback_query_id=c["id"])
        except RuntimeError: pass
    if d.startswith(("pul:", "yoq:")):
        if kim != EGA: return
        amal, chat, bid = d.split(":"); chat = int(chat); h = ol(chat)
        if h.get("id") != bid or h.get("q") != "kutish": return yoz(EGA, "Bu buyurtma allaqachon hal qilingan.")
        if amal == "yoq": h["q"] = "chek"; saqla(chat, h); yoz(chat, "To‘lov hali ko‘rinmadi. Chekni tekshirib, qayta yuboring yoki savolingizni yozing."); return yoz(EGA, "Mijozga aytildi.")
        h.update(q="yasalyapti", tur="toliq"); saqla(chat, h); db.sadd("ishlar", chat); navbat.put(chat)
        yoz(chat, "To‘lov tasdiqlandi ✅ Yakuniy videoni tayyorlayapman."); return yoz(EGA, "Tasdiqlandi, video tayyorlanyapti.")
    chat = kim; h = ol(chat); q = h.get("q")
    if q in ("yasalyapti", "kutish") and d != "odam": return yoz(chat, "Buyurtmangiz jarayonda, biroz kuting.")
    if d == "korish": return namuna_yubor(chat)
    if d == "odam":
        if q in (None, "bosh"): saqla(chat, {"q": "bosh"})
        return yoz(chat, "Savolingizni yozing, Axrorga yetkazaman.")
    if d == "buyurtma": saqla(chat, {"q": "nom", "id": uuid.uuid4().hex[:8], "tuz": h.get("tuz", 0)}); return yoz(chat, "Boshladik! Videoda chiqadigan <b>kompaniya nomini</b> yozing.")
    if q in ("logo", "soha"):
        if d == "sohalar": return soha_sora(chat, h)
        if d.startswith("soha:") and d[5:] in chizma.SOHA: h["soha"] = d[5:]; return logo_taklif(chat, h, 0)
        if d.startswith("yana:") and d[5:].isdigit(): h["soha"] = h.get("soha") or "boshqa"; return logo_taklif(chat, h, int(d[5:]) % 18)
        if d.startswith("belgi:") and d[6:].isdigit(): h.update(belgi=int(d[6:]) % 18, logo=None, q="matn"); saqla(chat, h); return matn_sora(chat)
    if d == "logosiz" and q == "logo": h.update(logo=None, belgi=None, q="matn"); saqla(chat, h); return matn_sora(chat)
    if d == "tayyormatn" and q == "matn": h["matn"] = "Aziz mehmonlarimiz! 2027-yil sizga quvonch va omad olib kelsin"; return tasdiq(chat, h)
    if d == "yasa" and q == "tasdiq":
        if h.get("tuz", 0) >= 3: return yoz(chat, "Bepul namunalar soni tugadi. O‘zgartirish uchun Axrorga yozing.", tugma([("💬 Axrorga yozish", "odam")]))
        h.update(q="yasalyapti", tur="namuna", tuz=h.get("tuz", 0) + 1); saqla(chat, h); db.sadd("ishlar", chat); navbat.put(chat)
        return yoz(chat, "Namunani tayyorlayapman, bir necha daqiqa kuting ⏳")
    if d == "maqul" and q == "korib": return tolov(chat, h)
    qadam(chat, h)  # eski xabardagi tugma: jim turmaydi, hozirgi qadamni ko'rsatadi

def qadam(chat, h):
    """Bosilgan tugma hozirgi qadamga to'g'ri kelmasa, mijozni turgan joyidan davom ettiradi."""
    q = h.get("q"); yoz(chat, "Bu tugma eski xabardan. Hozirgi qadamdan davom etamiz 👇")
    if q == "nom": return yoz(chat, "Videoda chiqadigan <b>kompaniya nomini</b> yozing.")
    if q == "soha": return soha_sora(chat, h)
    if q == "logo": return logo_taklif(chat, h, h.get("bosh", 0))
    if q == "matn": return matn_sora(chat)
    if q == "tasdiq": return tasdiq(chat, h)
    if q == "korib": return yoz(chat, f"<b>{x(h['nom'])}</b> uchun namuna tayyor. Yoqdimi?", tugma([("✅ Yoqdi, to‘layman", "maqul")], [("✏️ O‘zgartirish", "buyurtma")]))
    if q == "chek": return yoz(chat, f"To‘lov: <b>{PUL}</b>." + (f"\n\n{x(KARTA)}" if KARTA else "") + "\n\nTo‘lagach, chek rasmini shu yerga yuboring.", tugma([("💬 Axrorga yozish", "odam")]))
    saqla(chat, {"q": "bosh"}); yoz(chat, "Yangi buyurtma boshlaysizmi?", BOSH)

def ishchi():
    while True:
        chat = navbat.get(); h = ol(chat)
        try:
            if h.get("q") != "yasalyapti": continue
            with tempfile.TemporaryDirectory() as p:
                logo = None
                if h.get("logo"):
                    yol = tg("getFile", file_id=h["logo"])["file_path"]; logo = Path(p) / "logo"
                    logo.write_bytes(yukla(yol))
                elif h.get("belgi") is not None:
                    logo = Path(p) / "belgi.png"; logo3d("bitta", h["nom"], h.get("soha"), h["belgi"], logo)
                nam = h["tur"] == "namuna"; chiq = Path(p) / ("namuna.mp4" if nam else "tabrik-videosi.mp4")
                bosh = time.time(); video.yasa(h["nom"], h["matn"], logo, chiq, p, nam, uch=not h.get("logo") and h.get("belgi") is not None); log.info("video yasaldi (%s): %.0f s", h["tur"], time.time() - bosh)
                if nam:
                    h["q"] = "korib"; saqla(chat, h)  # tugma videodan keyin darhol bosilishi mumkin
                    tg("sendVideo", fayl=("video", chiq), chat_id=chat, caption="Namuna tayyor! Yakuniy videoda NAMUNA yozuvi bo‘lmaydi, sifati ham yuqori.",
                       supports_streaming=True, width=540, height=960, reply_markup=tugma([("✅ Yoqdi, to‘layman", "maqul")], [("✏️ O‘zgartirish", "buyurtma")]))
                else:
                    tg("sendDocument", fayl=("document", chiq), chat_id=chat, disable_content_type_detection=True,
                       caption="Videongiz tayyor, rahmat! 🎄\n\nInstagram’ga joylaganda «AI» belgisini yoqing, aks holda video tavsiyalarga chiqmasligi mumkin.")
                    h = {"q": "bosh"}; egaga(f"✅ Video mijozga yuborildi.", chat)
            saqla(chat, h)
        except Exception as xato:
            log.exception("ish bajarilmadi"); h["q"] = "tasdiq" if h.get("tur") == "namuna" else "kutish"
            if h.get("tur") == "namuna": h["tuz"] = max(0, h.get("tuz", 1) - 1)
            saqla(chat, h)
            try:
                yoz(chat, "Texnik nosozlik chiqdi, Axrorga xabar berdim.")
                egaga(f"⚠️ {x(h.get('nom'))}: video chiqmadi ({x(type(xato).__name__)}).", chat, tugma([("🔁 Qayta yuborish", f"pul:{chat}:{h.get('id')}")]) if h["q"] == "kutish" else None)
            except Exception: log.exception("xabar ketmadi")
        finally: db.srem("ishlar", chat)

qulf = threading.Lock()
class Kirish(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def javob(self, kod): self.send_response(kod); self.send_header("Content-Length", "2"); self.end_headers(); self.wfile.write(b"ok")
    def do_GET(self): self.javob(200)
    def do_POST(self):
        if not TOKEN or self.path != "/tg" or self.headers.get("X-Telegram-Bot-Api-Secret-Token") != SIR: return self.javob(403)
        u = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 1_000_000)))
        try:
            if db.set(f"u:{u['update_id']}", 1, nx=True, ex=KUN):  # Telegram qayta yuborsa, ikki marta bajarilmaydi
                with qulf: xabar(u["message"]) if "message" in u else bosildi(u["callback_query"]) if "callback_query" in u else None
        except Exception: log.exception("xabar ishlanmadi")
        self.javob(200)

def main():
    for chat in db.smembers("ishlar"): navbat.put(int(chat))  # qayta ishga tushganda yarim qolgan ishlar
    for chat in db.smembers("rasmlar"): rasmlar.put(int(chat))
    threading.Thread(target=ishchi, name="ishchi", daemon=True).start(); threading.Thread(target=rassom, name="rassom", daemon=True).start()
    server = ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT") or 10000)), Kirish)
    manzil = os.environ.get("RENDER_EXTERNAL_URL")
    if TOKEN:
        try: w = tg("getWebhookInfo"); log.info("Telegram navbati: %s, oxirgi xato: %s", w.get("pending_update_count"), w.get("last_error_message", "yo'q"))
        except RuntimeError as xato: log.warning("%s", xato)
    if not TOKEN: log.warning("BOT_TOKEN hali kiritilmagan, bot kutyapti")
    elif manzil: tg("setWebhook", url=manzil + "/tg", secret_token=SIR, allowed_updates=["message", "callback_query"]); buyruqlar(); log.info("Bot ulandi")
    server.serve_forever()
if __name__ == "__main__": main()
