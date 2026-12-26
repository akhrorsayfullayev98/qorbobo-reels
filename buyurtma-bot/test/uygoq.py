"""Bot o'zining tashqi manziliga vaqti-vaqti bilan so'rov yuborib turadi (Render bepul xizmatni 15 daqiqada uxlatadi)."""
import os, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, HTTPServer
keldi = []
class H(BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s): keldi.append(s.path); s.send_response(502 if len(keldi) == 1 else 200); s.end_headers()  # birinchisi xato: oqim to'xtab qolmasligi kerak
srv = HTTPServer(("127.0.0.1", 8911), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
rd = subprocess.Popen(["redis-server", "--port", "8912", "--save", "", "--dir", "/tmp"], stdout=subprocess.DEVNULL); time.sleep(1)
b = subprocess.Popen([sys.executable, "bot.py"], env=dict(os.environ, BOT_TOKEN="", EGA_ID="7", REDIS_URL="redis://127.0.0.1:8912", PORT="8913", RENDER_EXTERNAL_URL="http://127.0.0.1:8911", UYGOQ="1", PYTHONPATH="test", no_proxy="127.0.0.1"), stderr=subprocess.DEVNULL)
try: time.sleep(6); ok = len(keldi) >= 3 and set(keldi) == {"/"}; print("OK  " if ok else "XATO", "oʻzini uygʻoq tutadi, xatodan keyin ham davom etadi:", len(keldi), "soʻrov")
finally: b.kill(); rd.kill()
sys.exit(not ok)
