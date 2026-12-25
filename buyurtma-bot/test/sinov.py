import json,os,re,subprocess,sys,threading,time,urllib.request,urllib.error,hashlib
from http.server import *
from PIL import Image,ImageDraw
T="1:TEST"; out=[]; n=[100]
im=Image.new("RGBA",(500,300)); ImageDraw.Draw(im).polygon([(50,250),(250,30),(450,250)],fill=(200,120,20,255)); im.save("/tmp/logo.png")
class H(BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def o(s,d,c=200): b=d if isinstance(d,bytes) else json.dumps(d).encode(); s.send_response(c); s.send_header("Content-Length",str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s.o(open("/tmp/logo.png","rb").read())
    def do_POST(s):
        b=s.rfile.read(int(s.headers["Content-Length"])); m=s.path.split("/")[-1]; n[0]+=1
        if s.headers["Content-Type"].startswith("multipart"):
            p={k.decode():v.decode() for k,v in re.findall(rb'name="(\w+)"\r\n\r\n(.*?)\r\n',b[:6000],re.S)}
            i=b.index(b"\r\n\r\n",b.index(b"Content-Type: "))+4; e="png" if m=="sendPhoto" else "mp4"; open(f"/tmp/chiq-{n[0]}.{e}","wb").write(b[i:b.rindex(b"\r\n--")]); p["fayl"]=f"/tmp/chiq-{n[0]}.{e}"; p["reply_markup"]=json.loads(p.get("reply_markup","{}"))
        else: p=json.loads(b)
        if m!="answerCallbackQuery": out.append((m,p,n[0]))
        s.o({"ok":True,"result":{"file_path":"x.png"} if m=="getFile" else {"message_id":n[0],"video":{"file_id":"V"}}})
class SV(ThreadingHTTPServer): allow_reuse_address=True
def yoq():
    global api; api=SV(("127.0.0.1",8901),H); threading.Thread(target=api.serve_forever,daemon=True).start()
def uz(): api.shutdown(); api.server_close()
yoq()
rd=subprocess.Popen(["redis-server","--port","8902","--save","","--dir","/tmp"],stdout=subprocess.DEVNULL); time.sleep(1)
env=dict(os.environ,BOT_TOKEN=T,EGA_ID="7",TG_API="http://127.0.0.1:8901",REDIS_URL="redis://127.0.0.1:8902",PORT="8903",RENDER_EXTERNAL_URL="http://x",PYTHONPATH="test",no_proxy="127.0.0.1",KARTA="")
os.environ["no_proxy"]="127.0.0.1"
bot=lambda: subprocess.Popen(["/usr/bin/env","python3","bot.py"],env=env)
b=bot(); time.sleep(2); S=hashlib.sha256(("webhook"+T).encode()).hexdigest()[:40]; u=[0]
def post(d,s=S):
    u[0]+=1; r=urllib.request.Request("http://127.0.0.1:8903/tg",data=json.dumps(dict(d,update_id=u[0])).encode(),headers={"X-Telegram-Bot-Api-Secret-Token":s})
    try: return urllib.request.urlopen(r).status
    except urllib.error.HTTPError as e: return e.code
def msg(c,t=None,**k): post({"message":{"message_id":u[0]+1,"chat":{"id":c,"type":"private","first_name":"Ali"},**({"text":t} if t else {}),**k}})
def btn(c,d): post({"callback_query":{"id":"1","from":{"id":c},"data":d}})
def last(c): return [(m,p) for m,p,_ in out if str(p.get("chat_id"))==str(c)][-1]
def ok(nomi,shart): print(("OK  " if shart else "XATO"),nomi); return shart
def kut(f,s=400):
    t=time.time()
    while time.time()-t<s:
        if f(): return time.time()-t
        time.sleep(.5)
    return None
def rasm(c): return kut(lambda:last(c)[0]=="sendPhoto",60)
def rss(): return int(re.search(r"VmHWM:\s+(\d+)",open(f"/proc/{b.pid}/status").read())[1])//1024
try:
    ok("soxta webhook rad etiladi",post({"message":{}},"x")==403)
    uz(); threading.Timer(4,yoq).start(); msg(5,"/start"); ok("suhbatda aloqa 4 soniya uzilsa ham javob keladi",len(out)>0); ok("salom, bot ekanini aytadi","avtomatik" in last(5)[1]["text"])
    btn(5,"buyurtma"); msg(5,"Choʻqqi <Mehmonxona>"); ok("nomdan soha topildi, 3 logotip yuborildi",rasm(5)); r1=open(last(5)[1]["fayl"],"rb").read(); print("   ",last(5)[1]["fayl"])
    msg(5,"nima bu"); ok("notoʻgʻri javob ushlanadi","PNG" in last(5)[1]["text"])
    btn(5,"yana:3"); rasm(5); ok("boshqa variantlar boshqacha",open(last(5)[1]["fayl"],"rb").read()!=r1); btn(5,"belgi:5"); ok("tanlovdan keyin matn soʻraladi","Tabrik matnini" in last(5)[1]["text"])
    btn(5,"buyurtma"); msg(5,"Zanon"); ok("soha nomalum boʻlsa soʻraladi","Faoliyatingiz" in last(5)[1]["text"]); btn(5,"soha:kafe"); ok("soha tanlangach logotiplar",rasm(5)); k=len(out); btn(5,"yana:3"); btn(5,"yana:6"); btn(5,"yana:9"); time.sleep(9); ok("tez-tez bosilsa faqat oxirgisi keladi",[p["reply_markup"]["inline_keyboard"][0][0]["callback_data"] for m,p,_ in out[k:] if m=="sendPhoto"]==["belgi:9"])
    ro=[p for m,p,_ in out if m=="setMyCommands"]; ok("buyruqlar roʻyxati Telegramga berildi",len(ro)>=2 and len(ro[0]["commands"])==6 and ro[1]["scope"]["chat_id"]==7)
    ok("roʻyxat qoidaga mos",all(re.fullmatch(r"[a-z0-9_]{1,32}",k["command"]) and 1<=len(k["description"])<=256 for k in ro[1]["commands"]))
    msg(6,"/buyurtma"); ok("/buyurtma","kompaniya nomini" in last(6)[1]["text"]); msg(6,"/narx"); ok("/narx nom sifatida olinmaydi","150 000" in last(6)[1]["text"])
    msg(6,"/namuna"); ok("/namuna",last(6)[0]=="sendVideo"); msg(6,"/aloqa"); ok("/aloqa","Axrorga yetkazaman" in last(6)[1]["text"]); msg(6,"/xato"); msg(6,"/"); ok("nomaʼlum buyruqda roʻyxat","/bekor" in last(6)[1]["text"])
    msg(6,"/id"); ok("/id","6" in last(6)[1]["text"]); msg(6,"/bekor"); ok("/bekor","Bekor qilindi" in last(6)[1]["text"])
    msg(6,"/start"); k=[]
    for d in ("belgi:1","yasa","maqul","yana:3","logosiz","tayyormatn","soha:kafe","sohalar"): n0=len(out); btn(6,d); k.append(len(out)>n0)
    ok("eski tugmalar jim qolmaydi",all(k)); btn(6,"buyurtma"); btn(6,"yasa"); ok("eski tugma hozirgi qadamni eslatadi","kompaniya nomini" in last(6)[1]["text"])
    msg(6,"/start"); btn(6,"buyurtma"); msg(6,"Zanon"); msg(6,photo=[{"file_id":"C","file_size":9}]); ok("oʻz logotipi ham qabul qilinadi","Tabrik matnini" in last(6)[1]["text"])
    btn(5,"buyurtma"); msg(5,"Choʻqqi <Mehmonxona>"); rasm(5)
    btn(5,"belgi:2"); msg(5,"x"*120); ok("uzun matn rad etiladi","qisqaroq" in last(5)[1]["text"])
    msg(5,"Qadrli mehmonlar! Yangi yil muborak, qishda sizni kutamiz"); ok("tekshiruv, HTML xavfsiz","&lt;Mehmonxona&gt;" in last(5)[1]["text"])
    btn(5,"yasa"); btn(5,"yasa"); time.sleep(1)
    b.kill(); b.wait(); subprocess.run(["pkill","-f","asos540.mp4"]); b=bot(); print("    (bot yarim yoʻlda oʻchirib yoqildi)")
    t=kut(lambda:last(5)[0]=="sendVideo"); ok(f"namuna keldi ({t and round(t)} s), oʻchgandan keyin ham",t); nam=last(5)[1].get("fayl")
    btn(5,"maqul"); ok("egasiga toʻlov xabari",any("ma’qulladi" in p.get("text","") for m,p,_ in out if str(p.get("chat_id"))=="7"))
    mid=[i for m,p,i in out if str(p.get("chat_id"))=="7"][-1]; msg(7,"Karta: ...",reply_to_message={"message_id":mid}); ok("egasi javobi mijozga boradi",("copyMessage",5) in [(m,p.get("chat_id")) for m,p,_ in out])
    msg(5,photo=[{"file_id":"C"}]); d=[p for m,p,_ in out if "chek yubordi" in p.get("text","")][-1]["reply_markup"]["inline_keyboard"][0][0]["callback_data"]
    k=len(out); btn(5,d); time.sleep(1); ok("mijoz toʻlovni oʻzi tasdiqlay olmaydi",len(out)==k)
    btn(7,d); btn(7,d); time.sleep(3); uz(); print("    (Telegram aloqasi 60 soniyaga uzildi)"); time.sleep(60); yoq(); t=kut(lambda:last(5)[0]=="sendDocument"); ok(f"toʻlovdan keyin toʻliq video ({t and round(t)} s)",t); time.sleep(2)
    ok("video faqat bir marta yuborildi",sum(m=="sendDocument" for m,_,_ in out)==1)
    print("bot xotirasi MB",rss()); tol=last(5)[1].get("fayl") or [p for m,p,_ in out if m=="sendDocument"][-1]["fayl"]
    subprocess.run(f"ffprobe -v error -show_entries stream=codec_name,width,height,duration -of csv=p=0 {tol}; ls -la {nam} {tol}; ffmpeg -v error -y -ss 46 -i {nam} -ss 46 -i {tol} -filter_complex '[0]scale=540:960[a];[1]scale=540:960[b];[a][b]hstack' -frames:v 1 /tmp/n.jpg",shell=True)
finally: b.kill(); rd.kill()
