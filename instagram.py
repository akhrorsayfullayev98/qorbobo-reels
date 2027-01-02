"""Instagram'ga Reels joylash va GitHub bilan ishlash: ikkala agent (joylash_agenti.py, texnika_agenti.py) ishlatadi."""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

POLL = float(os.environ.get("POLL") or 20)


class ApiError(Exception):
    def __init__(self, status, info):
        self.status = status
        self.code = info.get("code")
        super().__init__(f"HTTP {status}, kod {self.code}: {info.get('message', 'noma’lum xato')}")


class Instagram:
    def __init__(self, token):
        self.token = token
        # IG... - Instagram orqali kirish tokeni, qolgani (EAA...) - Unified/Facebook login tokeni
        self.instagram_login = token.startswith("IG")
        host = "graph.instagram.com" if self.instagram_login else "graph.facebook.com"
        self.api = os.environ.get("IG_API") or f"https://{host}/v25.0"

    def account(self):
        """Tokenga ulangan Instagram akkauntining ID raqami."""
        if self.instagram_login:
            return self.call("GET", "me", {"fields": "user_id"})["user_id"]
        try:
            ids = [a["id"] for a in self.call("GET", "me/assigned_instagram_accounts", {"fields": "id"}).get("data", [])]
        except ApiError as error:
            if error.code not in (3, 10, 100, 200):
                raise
            ids = []
        if not ids:
            pages = self.call("GET", "me/accounts", {"fields": "instagram_business_account"}).get("data", [])
            ids = [p["instagram_business_account"]["id"] for p in pages if "instagram_business_account" in p]
        if len(set(ids)) != 1:
            sys.exit(f"Tokenga {len(set(ids))} ta Instagram akkaunt ulangan, bitta bo'lishi kerak. Hech narsa joylanmadi.")
        return ids[0]

    def call(self, method, path, params=None, body=None):
        url = path if path.startswith("http") else f"{self.api}/{path}"
        if params:
            url += "?" + urllib.parse.urlencode(params)
        request = urllib.request.Request(
            url,
            method=method,
            data=json.dumps(body).encode() if body is not None else None,
            headers={"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            try:
                info = json.load(error).get("error", {})
            except ValueError:
                info = {}
            raise ApiError(error.code, info) from None


def gh(*args, check=True):
    result = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and result.returncode:
        sys.exit(f"GitHub xatosi: {result.stderr.strip()}")
    return result


def publish(ig, url, caption, before=None, **extra):
    user = ig.account()
    # is_ai_generated: Instagram'ning rasmiy "AI info" belgisi. Belgi qabul qilinmasa, video joylanmaydi.
    box = ig.call("POST", f"{user}/media", body={
        "media_type": "REELS", "video_url": url, "caption": caption, "is_ai_generated": True, **extra})["id"]
    for _ in range(45):
        time.sleep(POLL)
        status = ig.call("GET", box, {"fields": "status_code,status"})
        if status["status_code"] == "FINISHED":
            if before:
                before()
            return ig.call("POST", f"{user}/media_publish", body={"creation_id": box})["id"]
        if status["status_code"] in ("ERROR", "EXPIRED"):
            sys.exit(f"Instagram videoni qabul qilmadi: {status.get('status')}")
    sys.exit("Instagram videoni 15 daqiqada tayyorlab ulgurmadi, keyingi safar qayta urinaman.")
