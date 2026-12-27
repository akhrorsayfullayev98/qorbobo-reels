#!/usr/bin/env python3
"""Tabrik videosi buyurtma boti: buyurtmani oladi va egasiga to'liq yuboradi. Egasi Qorboboli videoni
buyurtma xabariga javob qilib yuborsa, mijozga NAMUNA yozuvli nusxasi, to'lov tasdiqlangach asl nusxasi boradi.

Sozlamalar (muhit o'zgaruvchilari):
  BOT_TOKEN   BotFather bergan token (maxfiy)
  EGA_ID      egasining Telegram raqami (/id buyrug'i ko'rsatadi)
  KARTA       to'lov ma'lumoti, ixtiyoriy; bo'lmasa, egasi mijozga o'zi yozadi
  NARX        so'mda, standart 150000
  REDIS_URL   buyurtmalar saqlanadigan joy
Tashqi manzil RENDER_EXTERNAL_URL dan olinadi.
"""
import hashlib, hmac, html, io, json, logging, os, queue, re, signal, subprocess, sys, tempfile, threading, time, urllib.error, urllib.request, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import redis
from PIL import Image
import haqorat
import logo as chizma
import video
BU = Path(__file__).resolve().parent
TOKEN = os.environ.get("BOT_TOKEN", "").strip(); EGA = int(os.environ.get("EGA_ID") or 0)
API = os.environ.get("TG_API", "https://api.telegram.org")
NARX = int(os.environ.get("NARX") or 150000); KARTA = os.environ.get("KARTA", "").strip()
SIR = hashlib.sha256(("webhook" + TOKEN).encode()).hexdigest()[:40]
db = redis.from_url(os.environ.get("REDIS_URL", "redis://127.0.0.1:6379"), decode_responses=True)
navbat, rasmlar = queue.Queue(), queue.Queue(); ogir = threading.Lock()  # og'ir ishlar bittalab: server xotirasi 512 MB
KUN = 86400
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s"); log = logging.getLogger("bot")
MATN_KOP = 300
JARAYON = ("egada", "yasalyapti", "kutish")  # buyurtma egasida yoki to'lov tekshirilyapti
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

# ---------- agent: buyurtmani o'zi oladi, tayyor videoni o'zi yuklaydi ----------
TASHQI = os.environ.get("RENDER_EXTERNAL_URL", "")
def kalit(chat, bid): return hashlib.sha256(f"agent{SIR}:{chat}:{bid}".encode()).hexdigest()[:40]
def agentga(chat, h):
    """Ochiq buyurtmani jurnalga yozadi (jurnalni faqat Render egasi ko'radi). «manzil» shu bitta buyurtma uchun: video va logotip shu yerdan."""
    log.info("AGENT %s", json.dumps({"id": h["id"], "tur": "ozgartirish" if h.get("istak") else "buyurtma", "sinov": chat == EGA, "nom": h["nom"], "soha": h.get("soha") or "boshqa", "variant": h.get("belgi"), "oz_logotipi": bool(h.get("logo")),
                                     "matn": h["matn"], "istak": h.get("istak", ""), "tolangan": bool(h.get("tolangan")), "belgi": h.get("agent", ""), "aytilgan": h.get("aytilgan", ""), "manzil": f"{TASHQI}/agent/{chat}/{h['id']}/{kalit(chat, h['id'])}"}, ensure_ascii=False))
_ochiq = [0.]
def ochiqlar(majbur=False):
    if not majbur and time.time() - _ochiq[0] < 30: return
    _ochiq[0] = time.time(); n = 0
    for k in db.keys("h:*"):
        h = ol(k[2:])
        if bloklangan(int(k[2:])) and not h.get("tolangan"): continue  # bloklangan mijozga video yasalmaydi, blokdan chiqsa davom etadi
        if h.get("q") == "egada" and h.get("id") and h.get("matn"): agentga(int(k[2:]), h); n += 1
    log.info("AGENT ochiq buyurtmalar: %s", n)

def agent_sorovi(yol, tana=None):
    """/agent/CHAT/ID/KALIT[/logo|/xabar|/belgi] -> (kod, tur, javob)"""
    b = yol.strip("/").split("/"); amal = b[4] if len(b) == 5 else ""
    if len(b) not in (4, 5) or not b[1].lstrip("-").isdigit() or not hmac.compare_digest(b[3], kalit(b[1], b[2])): return 403, "text/plain", b"yo'q"
    chat = int(b[1]); h = ol(chat)
    if h.get("id") != b[2]: return 410, "text/plain", "buyurtma yopilgan".encode()
    if tana is None:
        if amal == "logo": return (200, "application/octet-stream", yukla(tg("getFile", file_id=h["logo"])["file_path"])) if h.get("logo") else (404, "text/plain", b"logo yo'q")
        return 200, "application/json", json.dumps({"holat": h.get("q")}).encode()
    if amal == "belgi":  # agent o'ziga eslatma qoldiradi: ish boshlandi, video raqami; keyingi ishga tushishda jurnalda ko'rinadi
        h["agent"] = time.strftime("%Y-%m-%dT%H:%MZ ", time.gmtime()) + tana.decode(errors="replace")[:600]; saqla(chat, h); return 200, "text/plain", b"ok"
    if amal == "xabar":
        h["aytilgan"] = time.strftime("%Y-%m-%dT%H:%MZ ", time.gmtime()) + tana.decode(errors="replace")[:200]; saqla(chat, h)
        egaga(f"🤖 Agent, <b>{x(h.get('nom'))}</b>: {x(tana.decode(errors='replace')[:900])}", chat); return 200, "text/plain", b"ok"
    if h.get("q") not in ("egada", "tuzat", "korib"): return 409, "text/plain", f"holat: {h.get('q')}".encode()
    if tana[4:8] != b"ftyp" or len(tana) > 20_000_000: return 415, "text/plain", "20 MB gacha mp4 kerak".encode()
    with tempfile.TemporaryDirectory() as p:
        f = Path(p) / "qorbobo-video.mp4"; f.write_bytes(tana); del tana
        r = tg("sendDocument", fayl=("document", f), chat_id=EGA, disable_content_type_detection=True, caption=f"🤖 Agent tayyorladi: {h['nom']}")
    db.set(f"j:{r['message_id']}", chat, ex=30 * KUN); h = ol(chat); [h.pop(k, None) for k in ("istak", "agent", "aytilgan")]; saqla(chat, h)
    ok = egasi_videosi(r, videosi(r), chat); log.info("AGENT video qabul qilindi: %s", b[2]); return (200, "text/plain", b"ok") if ok else (409, "text/plain", b"holat o'zgargan")

def yukla(yol):
    for tanaffus in (2, 5, 10, 20, 40, None):
        try:
            with urllib.request.urlopen(f"{API}/file/bot{TOKEN}/{yol}", timeout=60) as r: return r.read(21_000_000)
        except OSError as x:
            if tanaffus is None: raise RuntimeError(f"fayl yuklanmadi ({type(x).__name__})") from None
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

def bloklangan(chat): return chat != EGA and bool(db.get(f"blok:{chat}"))
def odob(m, chat, matn):
    """So'kingan mijoz birinchi marta ogohlantiriladi, ikkinchi marta bloklanadi. Xabari hech qayerga o'tmaydi. True: xabar to'xtatildi."""
    if chat == EGA or not haqorat.bormi(matn): return False
    oldin = db.get(f"ogoh:{chat}")
    if not oldin:
        db.set(f"ogoh:{chat}", matn[:300]); log.info("haqorat: ogohlantirildi")
        yoz(chat, "⚠️ <b>Ogohlantirish.</b> Xabaringizda haqoratli so‘z bor, shuning uchun u qabul qilinmadi va Axrorga yetkazilmadi.\n\nIltimos, odob bilan qayta yozing. Yana takrorlansa, botda <b>bloklanasiz</b>."); return True
    db.set(f"blok:{chat}", 1); log.info("haqorat: bloklandi"); h = ol(chat); k = m["chat"]
    ism = " ".join(filter(None, (k.get("first_name"), k.get("last_name")))) or "Mijoz"
    try: yoz(chat, "🚫 Ogohlantirishdan keyin ham haqoratli so‘z yozganingiz uchun bloklandingiz. Bot endi xabarlaringizni qabul qilmaydi.")
    except RuntimeError as xato: log.warning("%s", xato)  # mijoz botni o'zi to'xtatgan bo'lishi mumkin
    egaga(f"🚫 <b>Mijoz bloklandi:</b> <a href=\"tg://user?id={chat}\">{x(ism)}</a>" + (f" (@{x(k['username'])})" if k.get("username") else "") + f"\n\n1-xabar: <i>{x(oldin)}</i>\n2-xabar: <i>{x(matn[:300])}</i>\n\n"
          + (f"Ochiq buyurtmasi bor: <b>{x(h['nom'])}</b>" + (" (to‘langan)" if h.get("tolangan") else "") + ".\n\n" if h.get("nom") and h.get("q") in JARAYON + ("tuzat", "korib", "chek") else "")
          + "Telegram botlarga «spam» shikoyatini yuborishga ruxsat bermaydi. Xohlasangiz, ismini bosib, profilidan o‘zingiz yuboring.", chat, tugma([("🔓 Blokdan chiqarish", f"ochir:{chat}")])); return True

SALOM = ("Assalomu alaykum! Men Axrorning <b>avtomatik yordamchisi</b>man (bot).\n\n"
         "Kompaniyangiz uchun Yangi yil tabrik videosi tayyorlaymiz: <b>Qorbobo</b> mijozlaringizni kompaniyangiz nomidan, siz yozgan so‘z bilan o‘zbekcha tabriklaydi. "
         "Logotipingiz bo‘lmasa, nomingizga mos 3D logotipni o‘zim chizib beraman. Video sun’iy intellekt yordamida yaratiladi.\n\n"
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
    h = ol(chat); q = h.get("q")
    if nom == "id": return yoz(chat, f"Telegram raqamingiz: <code>{chat}</code>")
    if nom == "narx": return yoz(chat, f"Bitta video narxi <b>{PUL}</b>. Avval bepul namunani ko‘rasiz, yoqsa keyin to‘laysiz. Video tik formatda, Instagram va YouTube Shorts uchun.", tugma([("🎬 Buyurtma berish", "buyurtma")]))
    if nom == "bekor":
        if q in ("yasalyapti", "kutish") or h.get("tolangan"): return yoz(chat, "Video tayyorlanyapti yoki to‘lov tekshirilyapti, hozir bekor qilib bo‘lmaydi. Axrorga yozing.", tugma([("💬 Axrorga yozish", "odam")]))
        if q in ("egada", "tuzat", "korib", "chek"): egaga(f"❌ <b>{x(h.get('nom'))}</b> buyurtmani bekor qildi, video kerak emas.", chat)
        saqla(chat, {"q": "bosh"}); return yoz(chat, "Bekor qilindi. Yangi buyurtma uchun tugmani bosing.", BOSH)
    amal = next((a for k, _, a in BUYRUQ if k == nom), None)
    if amal: return bosildi({"from": {"id": chat}, "data": amal})
    yoz(chat, "Bunday buyruq yo‘q. Mavjudlari:\n\n" + "\n".join(f"/{k} – {i}" for k, i, _ in BUYRUQ))

def namuna_yubor(chat):
    n = db.get("namuna:qorbobo")  # video file_id yoki «xabar:RAQAM» (egasining bot bilan chatidagi video)
    if n and n.startswith("xabar:"): tg("copyMessage", chat_id=chat, from_chat_id=EGA, message_id=int(n[6:]), caption="")
    elif n: tg("sendVideo", chat_id=chat, video=n)
    else: yoz(chat, "Yangi namuna videosi tez orada shu yerda bo‘ladi. Buyurtma bersangiz, avval o‘zingizning videongizni bepul namuna qilib ko‘rasiz.", tugma([("🎬 Buyurtma berish", "buyurtma")]))
def namuna_qoy(xabar_id, v=None):
    db.set("namuna:qorbobo", v["file_id"] if v else f"xabar:{xabar_id}")
    yoz(EGA, "✓ Endi «Tayyor videoni ko‘rish» tugmasi shu videoni ko‘rsatadi. Tekshirib ko‘ring:", tugma([("👀 Tayyor videoni ko‘rish", "korish")]))

def tasdiq(chat, h):
    h["q"] = "tasdiq"; saqla(chat, h)
    yoz(chat, f"Tekshirib chiqing:\n\n<b>Nomi:</b> {x(h['nom'])}\n<b>Logotip:</b> {'o‘zingizniki' if h.get('logo') else f"bot chizgani, {h['belgi'] % 3 + 1}-variant" if h.get('belgi') is not None else 'yo‘q'}\n<b>Tabrik:</b>\n{x(h['matn'])}",
        tugma([("✅ To‘g‘ri, buyurtma beraman", "yasa")], [("✏️ Boshidan kiritish", "buyurtma")]))

def tolov(chat, h):
    h["q"] = "chek"; saqla(chat, h)
    yoz(chat, f"Zo‘r! To‘lov: <b>{PUL}</b>\n\n" + (f"{x(KARTA)}\n\nTo‘lagach, chek rasmini shu yerga yuboring." if KARTA else
        "To‘lov ma’lumotini Axror hozir shu yerga yozadi. To‘lagach, chek rasmini yuboring."))
    egaga(f"💰 <b>{x(h['nom'])}</b> namunani ma’qulladi, {PUL} to‘lashga tayyor." + ("" if KARTA else "\nShu xabarga javob qilib to‘lov ma’lumotini yozing."), chat)

def videosi(m):
    """Xabardagi video: Telegram videosi yoki fayl qilib yuborilgani."""
    d = m.get("document") or {}
    return m.get("video") or (d if d.get("mime_type", "").startswith("video/") else None)

def egasi_videosi(m, v, chat):
    """Egasi buyurtma xabariga video bilan javob berdi. To'lanmagan bo'lsa, mijozga asl nusxa bormaydi."""
    h = ol(chat); q = h.get("q")
    if q in (None, "bosh"): return False  # buyurtma yo'q: oddiy xabar sifatida o'tadi
    if q not in ("egada", "tuzat", "korib", "chek", "kutish"): yoz(EGA, "Yuborilmadi: mijoz yangi buyurtma boshlagan yoki oldingi video hali tayyorlanyapti."); return True
    if v.get("file_size", 0) > 20_000_000: yoz(EGA, "Yuborilmadi: video 20 MB dan katta. Kichikroq nusxasini shu buyurtmaga javob qilib yuboring."); return True
    h.update(video=v["file_id"], vxabar=m["message_id"])
    if q in ("chek", "kutish"): saqla(chat, h); yoz(EGA, "✓ Video yangilandi. To‘lov tasdiqlangach mijozga boradi."); return True
    h.update(q="yasalyapti", tur="toliq" if h.get("tolangan") else "namuna"); saqla(chat, h); db.sadd("ishlar", chat); navbat.put(chat)
    yoz(EGA, "✓ To‘lov qilingan, video mijozga yuborilyapti." if h.get("tolangan") else "✓ Qabul qildim. Mijozga NAMUNA yozuvli nusxasi boradi, asl nusxasi to‘lovdan keyin."); return True

def xabar(m):
    chat = m["chat"]["id"]; matn = (m.get("text") or "").strip(); 
    if m["chat"]["type"] != "private" or bloklangan(chat) or odob(m, chat, matn or (m.get("caption") or "").strip()): return
    if matn.startswith("/") and not matn.startswith("/start"): return buyruq(chat, matn[1:].split("@")[0].split()[0].lower() if matn[1:].strip() else "")
    v = videosi(m)
    izoh = (m.get("caption") or "").strip().lower(); javobga = (m.get("reply_to_message") or {}).get("message_id")
    if chat == EGA and v and ("namuna" in izoh or not (javobga and db.get(f"j:{javobga}"))):  # egasi buyurtmaga javob qilmay video yubordi
        if "namuna" in izoh: return namuna_qoy(m["message_id"], v if m.get("video") else None)
        return tg("sendMessage", chat_id=chat, text="Video keldi. Uni «Tayyor videoni ko‘rish» tugmasiga namuna qilib qo‘yaymi?\n\nMijoz buyurtmasi uchun bo‘lsa, videoni o‘sha buyurtma xabariga javob qilib yuboring.",
                  reply_to_message_id=m["message_id"], reply_markup=tugma([("✅ Namuna qilib qo‘y", f"namuna:{m['message_id']}")]))
    if chat == EGA and m.get("reply_to_message"):
        kim = db.get(f"j:{m['reply_to_message']['message_id']}")
        if kim and v and egasi_videosi(m, v, int(kim)): return
        if kim: tg("copyMessage", chat_id=int(kim), from_chat_id=chat, message_id=m["message_id"]); return yoz(chat, "✓ Mijozga yuborildi")
    h = ol(chat); q = h.get("q")
    if matn.startswith("/start") or not q:
        if q in JARAYON + ("chek", "korib", "tuzat"): return yoz(chat, "Buyurtmangiz jarayonda. Savolingiz bo‘lsa, yozing.", tugma([("💬 Axrorga yozish", "odam")]))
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
        if not 3 <= len(matn) <= MATN_KOP: return yoz(chat, f"Tabrikni {MATN_KOP} harfgacha yozing" + (f", hozir {len(matn)} ta." if matn else "."))
        h["matn"] = matn; return tasdiq(chat, h)
    if q == "tuzat":
        if not matn: return yoz(chat, "Nimani o‘zgartirish kerakligini matn qilib yozing.")
        egaga(f"✏️ <b>{x(h['nom'])}</b> videoga o‘zgartirish so‘radi:\n\n{x(matn)}\n\n🤖 Agent tuzatishga harakat qiladi. O‘zingiz ham yangi videoni shu xabarga javob qilib yuborishingiz mumkin.", chat)
        h.update(q="egada", istak=matn[:600], agent="", aytilgan=""); saqla(chat, h); agentga(chat, h); return yoz(chat, "Axrorga yetkazdim. Yangilangan namunani shu yerga yuboraman.")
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

def logo3d(amal, nom, soha, n, yol, kerak=None):
    """Logotipni alohida jarayonda chizadi. kerak() yolg'on bo'lib qolsa, to'xtatadi va False qaytaradi."""
    while not ogir.acquire(timeout=1):
        if kerak and not kerak(): return False
    try: return _logo3d(amal, nom, soha, n, yol, kerak)
    finally: ogir.release()

def _logo3d(amal, nom, soha, n, yol, kerak):
    p = subprocess.Popen(["nice", "-n", "15", sys.executable, str(BU / "logo3d.py"), amal, nom, soha or "boshqa", str(n), str(yol)], start_new_session=True)
    bosh = time.time()
    while p.poll() is None:
        if time.time() - bosh > 1500 or (kerak and not kerak()):
            os.killpg(p.pid, signal.SIGKILL); p.wait()
            if kerak and not kerak(): return False
            raise RuntimeError("logotip juda uzoq chizildi")
        time.sleep(.5)
    if p.returncode: raise RuntimeError("logotip chizilmadi")
    return True

BOSHQA = lambda bosh: [[("🔄 Boshqa variantlar", f"yana:{(bosh + 3) % chizma.VARIANT}")], [("🏷 Sohani almashtirish", "sohalar"), ("Logotipsiz", "logosiz")]]
def logo_taklif(chat, h, bosh):
    """Uchta 3D logotipni alohida oqimda chizdiradi, suhbat to'xtab qolmaydi."""
    h.update(q="logo", bosh=bosh); saqla(chat, h); db.delete(f"lk:{chat}"); db.sadd("rasmlar", chat); rasmlar.put(chat)
    yoz(chat, f"🎨 <b>{x(h['nom'])}</b> uchun uchta 3D logotip yasayapman. Birinchisida harflar tepadan, ikkinchisida uzoqdan, uchinchisida {'yerni qo‘porib chiqadi' if bosh % 21 == 0 else 'yon tomonlardan keladi'}. Ustida qor, orqasida bayram chiroqlari bor.\n\n"
        "Bir daqiqacha ichida uchalasining rasmi keladi. Keyin har bir rasm birin-ketin yuqori sifatli videoga aylanadi, har biriga taxminan 5 daqiqa ketadi. Yoqqanini kutmasdan tanlasangiz ham bo‘ladi.\n\n<i>O‘z logotipingiz bo‘lsa, uni shu yerga rasm qilib yuboring.</i>", tugma(*BOSHQA(bosh)))

def rassom():
    """Avval uchta tiniq rasm yuboradi (har biri ~15 soniya), keyin har birini o'z joyida videoga almashtiradi. Boshqa mijoz kutayotgan bo'lsa, har ishdan keyin navbat beradi."""
    while True:
        chat = rasmlar.get(); h = ol(chat); bosh = h.get("bosh", 0)
        def kerak():  # mijoz tanlagan yoki boshqasiga o'tgan bo'lsa, chizish to'xtaydi
            y = ol(chat); return y.get("q") == "logo" and all(y.get(k) == h.get(k) for k in ("id", "nom", "soha", "bosh"))
        try:
            if not kerak() or chat in list(rasmlar.queue): continue
            belgi = f"{h.get('id')}:{bosh}"; yozuv = db.get(f"lk:{chat}") or ""; yozuv = json.loads(yozuv) if yozuv.startswith("{") else {}
            if yozuv.get("k") != belgi: yozuv = {"k": belgi, "rasm": [], "video": 0}
            while yozuv["video"] < 3:  # qayta ishga tushganda yuborilganlari takrorlanmaydi
                i = len(yozuv["rasm"]); rasmmi = i < 3; i = i if rasmmi else yozuv["video"]
                izoh = f"{i + 1}-variant: harflar {chizma.kirish_nomi(h['nom'], bosh + i)}" + ("\n\n🎬 Videosi chizilyapti, tayyor bo‘lgach shu rasm o‘rnida harakatlanadi." if rasmmi else "") + ("\n\nQaysi biri yoqdi? «Boshqa variantlar» tugmasini bossangiz, uslub, rang, shrift va harflarning kelishi o‘zgaradi: jami 21 xil harakat bor." if i == 2 else "")
                tugmalar = tugma([(f"✅ {i + 1}-variantni tanlash", f"belgi:{bosh + i}")], *(BOSHQA(bosh) if i == 2 else []))
                with tempfile.TemporaryDirectory() as p:
                    yol = Path(p) / ("logotip.png" if rasmmi else "logotip.mp4"); b = time.time()
                    if not logo3d("kadr" if rasmmi else "variant", h["nom"], h.get("soha"), bosh + i, yol, kerak) or not kerak(): break
                    log.info("3D logotip %s: %.0f s", "rasmi" if rasmmi else "videosi", time.time() - b)
                    if rasmmi: yozuv["rasm"].append(tg("sendPhoto", fayl=("photo", yol), chat_id=chat, caption=izoh, reply_markup=tugmalar)["message_id"])
                    else:
                        try: tg("editMessageMedia", fayl=("v", yol), chat_id=chat, message_id=yozuv["rasm"][i], media={"type": "animation", "media": "attach://v", "width": 1080, "height": 912, "caption": izoh}, reply_markup=tugmalar)
                        except RuntimeError as x: log.info("rasm almashmadi, alohida yuboriladi: %s", x); tg("sendAnimation", fayl=("animation", yol), chat_id=chat, width=1080, height=912, caption=izoh, reply_markup=tugmalar)
                        yozuv["video"] += 1
                db.set(f"lk:{chat}", json.dumps(yozuv), ex=KUN)
                if yozuv["video"] == 3: yoz(chat, "✅ Uchala logotipning videosi tayyor. Yuqoridagi rasmlar endi harakatlanadi: yoqqanining tagidagi tugmani bosing.")
                elif not rasmlar.empty(): rasmlar.put(chat); break
        except Exception:
            log.exception("logotip chizilmadi")
            try: yoz(chat, "Logotip chizishda nosozlik chiqdi.", tugma([("🔁 Qayta urinish", f"yana:{h.get('bosh', 0)}")], [("Logotipsiz davom etish", "logosiz")]))
            except Exception: log.exception("xabar ketmadi")
        finally:
            if chat not in list(rasmlar.queue): db.srem("rasmlar", chat)

NAMUNA_MATN = "Assalomu alaykum, aziz mijozlar! Kirib kelayotgan 2027-yil bilan sizni chin dildan tabriklaymiz! Yangi yil xonadoningizga tinchlik, sog‘lik va baraka olib kelsin. Yangi yilingiz muborak bo‘lsin!"
def matn_sora(chat): yoz(chat, f"<b>Qorbobo aytadigan so‘zni</b> yozing, {MATN_KOP} harfgacha. U so‘zingizni o‘zgartirmasdan aytadi. Masalan:\n\n<i>{NAMUNA_MATN}</i>",
                         tugma([("Shu matnni ishlatish", "tayyormatn")]))

def bosildi(c):
    d = c.get("data", ""); kim = c["from"]["id"]
    if c.get("id"):  # buyruq orqali chaqirilganda tugma bo'lmaydi
        try: tg("answerCallbackQuery", callback_query_id=c["id"])
        except RuntimeError: pass
    if bloklangan(kim): return
    if d.startswith("ochir:"):
        if kim != EGA or not d[6:].isdigit(): return
        if not db.get(f"blok:{d[6:]}"): return yoz(EGA, "Bu mijoz bloklanmagan.")
        db.delete(f"blok:{d[6:]}", f"ogoh:{d[6:]}"); yoz(EGA, "✓ Blokdan chiqarildi.")
        return yoz(int(d[6:]), "Blokdan chiqarildingiz, yozishingiz mumkin. Iltimos, odob saqlang.")
    if d.startswith("namuna:"): return namuna_qoy(int(d[7:])) if kim == EGA and d[7:].isdigit() else None
    if d.startswith(("pul:", "yoq:")):
        if kim != EGA: return
        amal, chat, bid = d.split(":"); chat = int(chat); h = ol(chat)
        if h.get("id") != bid or h.get("q") != "kutish": return yoz(EGA, "Bu buyurtma allaqachon hal qilingan.")
        if amal == "yoq": h["q"] = "chek"; saqla(chat, h); yoz(chat, "To‘lov hali ko‘rinmadi. Chekni tekshirib, qayta yuboring yoki savolingizni yozing."); return yoz(EGA, "Mijozga aytildi.")
        h.update(q="yasalyapti", tur="toliq"); saqla(chat, h); db.sadd("ishlar", chat); navbat.put(chat)
        yoz(chat, "To‘lov tasdiqlandi ✅ Yakuniy videoni tayyorlayapman."); return yoz(EGA, "Tasdiqlandi, video tayyorlanyapti.")
    chat = kim; h = ol(chat); q = h.get("q")
    if d == "korish": return namuna_yubor(chat)
    if q in JARAYON and d != "odam": return yoz(chat, "Buyurtmangiz jarayonda. Tayyor bo‘lgach, shu yerga yozaman.")
    if d == "odam":
        if q in (None, "bosh"): saqla(chat, {"q": "bosh"})
        return yoz(chat, "Savolingizni yozing, Axrorga yetkazaman.")
    if d == "buyurtma": saqla(chat, {"q": "nom", "id": uuid.uuid4().hex[:8]}); return yoz(chat, "Boshladik! Videoda chiqadigan <b>kompaniya nomini</b> yozing.")
    if q in ("logo", "soha"):
        if d == "sohalar": return soha_sora(chat, h)
        if d.startswith("soha:") and d[5:] in chizma.SOHA: h["soha"] = d[5:]; return logo_taklif(chat, h, 0)
        if d.startswith("yana:") and d[5:].isdigit(): h["soha"] = h.get("soha") or "boshqa"; return logo_taklif(chat, h, int(d[5:]) % chizma.VARIANT)
        if d.startswith("belgi:") and d[6:].isdigit(): h.update(belgi=int(d[6:]) % chizma.VARIANT, logo=None, q="matn"); saqla(chat, h); return matn_sora(chat)
    if d == "logosiz" and q == "logo": h.update(logo=None, belgi=None, q="matn"); saqla(chat, h); return matn_sora(chat)
    if d == "tayyormatn" and q == "matn": h["matn"] = NAMUNA_MATN; return tasdiq(chat, h)
    if d == "yasa" and q == "tasdiq":
        h.update(q="egada", tur="buyurtma"); saqla(chat, h); db.sadd("ishlar", chat); navbat.put(chat)
        return yoz(chat, "Buyurtmangiz qabul qilindi ✅ Bepul namuna tayyor bo‘lgach, shu yerga yuboraman.")
    if d == "maqul" and q == "korib": return tolov(chat, h) if h.get("video") else tasdiq(chat, h)
    if d == "tuzat" and q == "korib": h["q"] = "tuzat"; saqla(chat, h); return yoz(chat, "Nimani o‘zgartiramiz? Bitta xabarda yozing.")
    qadam(chat, h)  # eski xabardagi tugma: jim turmaydi, hozirgi qadamni ko'rsatadi

KORIB = tugma([("✅ Yoqdi, to‘layman", "maqul")], [("✏️ O‘zgartirish", "tuzat")])
def qadam(chat, h):
    """Bosilgan tugma hozirgi qadamga to'g'ri kelmasa, mijozni turgan joyidan davom ettiradi."""
    q = h.get("q"); yoz(chat, "Bu tugma eski xabardan. Hozirgi qadamdan davom etamiz 👇")
    if q == "nom": return yoz(chat, "Videoda chiqadigan <b>kompaniya nomini</b> yozing.")
    if q == "soha": return soha_sora(chat, h)
    if q == "logo": return logo_taklif(chat, h, h.get("bosh", 0))
    if q == "matn": return matn_sora(chat)
    if q == "tasdiq": return tasdiq(chat, h)
    if q == "korib": return yoz(chat, f"<b>{x(h['nom'])}</b> uchun namuna tayyor. Yoqdimi?", KORIB)
    if q == "tuzat": return yoz(chat, "Videoda nimani o‘zgartirish kerakligini yozing.")
    if q == "chek": return yoz(chat, f"To‘lov: <b>{PUL}</b>." + (f"\n\n{x(KARTA)}" if KARTA else "") + "\n\nTo‘lagach, chek rasmini shu yerga yuboring.", tugma([("💬 Axrorga yozish", "odam")]))
    saqla(chat, {"q": "bosh"}); yoz(chat, "Yangi buyurtma boshlaysizmi?", BOSH)

def buyurtma_egaga(chat, h, p):
    """Egasiga to'liq buyurtma: nomi, Qorbobo aytadigan so'z va logotip rasmi."""
    if not EGA: raise RuntimeError("EGA_ID kiritilmagan")
    agentga(chat, h)
    egaga(f"🆕 <b>Buyurtma: {x(h['nom'])}</b>" + (" (to‘langan)" if h.get("tolangan") else "") + f"\n\n<b>Qorbobo aytadigan so‘z:</b>\n<code>{x(h['matn'])}</code>\n\n"
          "🤖 Videoni agent o‘zi tayyorlab, mijozga yuboradi. Istasangiz, o‘zingiz ham <b>shu xabarga javob qilib</b> video yuborishingiz mumkin (20 MB gacha).", chat)
    db.set(f"bk:{h.get('id')}", 1, ex=KUN)
    if h.get("logo"): logo = Path(p) / "logotip.png"; Image.open(io.BytesIO(yukla(tg("getFile", file_id=h["logo"])["file_path"]))).convert("RGBA").save(logo)
    elif h.get("belgi") is not None: logo = Path(p) / "logotip.png"; logo3d("rasm", h["nom"], h.get("soha"), h["belgi"], logo)
    else: return
    r = tg("sendDocument", fayl=("document", logo), chat_id=EGA, caption=f"{h['nom']}: logotip"); db.set(f"j:{r['message_id']}", chat, ex=30 * KUN)
    if h.get("belgi") is None: return
    try:  # tiniq 3D animatsiya: mijozga ham, egasiga ham. Chiqmasa ham buyurtma o'z kuchida qoladi
        yol = Path(p) / "logotip-3d.mp4"; b = time.time(); kerak = lambda: ol(chat).get("id") == h.get("id")
        if not logo3d("animatsiya", h["nom"], h.get("soha"), h["belgi"], yol, kerak): return
        log.info("katta 3D logotip: %.0f s", time.time() - b)
        r = tg("sendDocument", fayl=("document", yol), chat_id=EGA, disable_content_type_detection=True, caption=f"{h['nom']}: 3D logotip animatsiyasi"); db.set(f"j:{r['message_id']}", chat, ex=30 * KUN)
        tg("sendAnimation", fayl=("animation", yol), chat_id=chat, width=1080, height=1080, caption="✨ Tanlagan logotipingiz, yuqori sifatda. Namuna videosi tayyor bo‘lgach, shu yerga yuboraman.")
    except Exception: log.exception("katta logotip yuborilmadi")

def ishchi():
    while True:
        chat = navbat.get(); h = ol(chat)
        try:
            if h.get("q") not in ("egada", "yasalyapti"): continue
            if not h.get("video"):  # yangi buyurtma yoki eski tartibda qolgan ish
                if h.get("tur") == "toliq": h["tolangan"] = True
                h.update(q="egada", tur="buyurtma"); saqla(chat, h)
            with tempfile.TemporaryDirectory() as p:
                if h["tur"] == "buyurtma":
                    if db.get(f"bk:{h.get('id')}"): continue  # qayta ishga tushganda ikki marta bormaydi
                    buyurtma_egaga(chat, h, p); continue
                if h["tur"] == "namuna":
                    kir, chiq = Path(p) / "asl", Path(p) / "namuna.mp4"; kir.write_bytes(yukla(tg("getFile", file_id=h["video"])["file_path"]))
                    b = time.time()
                    with ogir: eni, boyi = video.namunala(kir, chiq, p)
                    log.info("namuna tayyor: %.0f s", time.time() - b)
                    h["q"] = "korib"; saqla(chat, h)  # tugma videodan keyin darhol bosilishi mumkin
                    tg("sendVideo", fayl=("video", chiq), chat_id=chat, caption="Namuna tayyor! Yakuniy videoda NAMUNA yozuvi bo‘lmaydi, sifati ham yuqori.",
                       supports_streaming=True, width=eni, height=boyi, reply_markup=KORIB)
                else:
                    tg("copyMessage", chat_id=chat, from_chat_id=EGA, message_id=h["vxabar"],
                       caption="Videongiz tayyor, rahmat! 🎄\n\nInstagram’ga joylaganda «AI» belgisini yoqing, aks holda video tavsiyalarga chiqmasligi mumkin.")
                    saqla(chat, {"q": "bosh"}); egaga("✅ Video mijozga yuborildi.", chat)
        except Exception as xato:
            log.exception("ish bajarilmadi"); tur = h.get("tur"); h["q"] = {"buyurtma": "tasdiq", "namuna": "egada"}.get(tur, "kutish")
            if tur == "buyurtma" and h.get("tolangan"): h["q"] = "egada"
            saqla(chat, h)
            try:
                if tur == "buyurtma" and h["q"] == "tasdiq": yoz(chat, "Buyurtmani yuborishda nosozlik chiqdi.", tugma([("🔁 Qayta yuborish", "yasa")]))
                egaga(f"⚠️ {x(h.get('nom'))}: " + {"buyurtma": "buyurtma to‘liq kelmadi", "namuna": "namuna tayyorlanmadi, videoni qayta yuboring"}.get(tur, "video mijozga ketmadi") + f" ({x(type(xato).__name__)}).",
                      chat, tugma([("🔁 Qayta yuborish", f"pul:{chat}:{h.get('id')}")]) if h["q"] == "kutish" else None)
            except Exception: log.exception("xabar ketmadi")
        finally: db.srem("ishlar", chat)

def uygoq():
    """Render bepul xizmatni 15 daqiqa so'rovsiz qolsa uxlatadi, uxlaganda Telegram 502 oladi. Shuning uchun bot o'z tashqi manziliga so'rov yuborib turadi."""
    while True:
        time.sleep(int(os.environ.get("UYGOQ") or 600))
        try:
            with urllib.request.urlopen(TASHQI + "/", timeout=60): pass
        except Exception as xato: log.warning("uyg'oq tutish so'rovi o'tmadi: %s", type(xato).__name__)

qulf = threading.Lock()
class Kirish(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def javob(self, kod, tur="text/plain", tana=b"ok"): self.send_response(kod); self.send_header("Content-Type", tur); self.send_header("Content-Length", str(len(tana))); self.end_headers(); self.wfile.write(tana)
    def agent(self, tana=None):
        try: self.javob(*agent_sorovi(self.path, tana))
        except Exception: log.exception("agent so'rovi"); self.javob(500)
    def do_GET(self):
        if self.path.startswith("/agent/"): return self.agent()
        self.javob(200)
        if self.path == "/agent": ochiqlar()  # agent uyg'otganda ochiq buyurtmalar jurnalga qayta yoziladi
    def do_POST(self):
        if self.path.startswith("/agent/"):
            n = int(self.headers.get("Content-Length") or 0); b = self.path.strip("/").split("/")
            if len(b) < 4 or not hmac.compare_digest(b[3], kalit(b[1], b[2])) or not 0 < n <= 21_000_000: return self.javob(403)
            return self.agent(self.rfile.read(n))
        if not TOKEN or self.path != "/tg" or self.headers.get("X-Telegram-Bot-Api-Secret-Token") != SIR: return self.javob(403)
        u = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 1_000_000)))
        try:
            if db.set(f"u:{u['update_id']}", 1, nx=True, ex=KUN):  # Telegram qayta yuborsa, ikki marta bajarilmaydi
                m = u.get("message") or {}; kim = (m.get("chat") or (u.get("callback_query") or {}).get("from") or {}).get("id")
                log.info("keldi: %s, %s", next((k for k in ("video", "document", "photo", "text") if k in m), "tugma" if "callback_query" in u else "boshqa"), "egasi" if kim == EGA else "mijoz")
                with qulf: xabar(u["message"]) if "message" in u else bosildi(u["callback_query"]) if "callback_query" in u else None
        except Exception: log.exception("xabar ishlanmadi")
        self.javob(200)

def main():
    for chat in db.smembers("ishlar"): navbat.put(int(chat))  # qayta ishga tushganda yarim qolgan ishlar
    for chat in db.smembers("rasmlar"): rasmlar.put(int(chat))
    threading.Thread(target=ishchi, name="ishchi", daemon=True).start(); threading.Thread(target=rassom, name="rassom", daemon=True).start()
    if TASHQI: threading.Thread(target=uygoq, name="uygoq", daemon=True).start()
    server = ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT") or 10000)), Kirish)
    manzil = os.environ.get("RENDER_EXTERNAL_URL")
    if TOKEN:
        try: w = tg("getWebhookInfo"); log.info("Telegram navbati: %s, oxirgi xato: %s", w.get("pending_update_count"), w.get("last_error_message", "yo'q"))
        except RuntimeError as xato: log.warning("%s", xato)
    if not TOKEN: log.warning("BOT_TOKEN hali kiritilmagan, bot kutyapti")
    elif manzil: tg("setWebhook", url=manzil + "/tg", secret_token=SIR, allowed_updates=["message", "callback_query"]); buyruqlar(); log.info("Bot ulandi"); ochiqlar(True)
    server.serve_forever()
if __name__ == "__main__": main()
