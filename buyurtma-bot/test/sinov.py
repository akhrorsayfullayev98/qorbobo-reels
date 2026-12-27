import json,os,re,subprocess,sys,threading,time,urllib.request,urllib.error,hashlib
from http.server import *
from PIL import Image,ImageDraw
T="1:TEST"; out=[]; n=[100]
im=Image.new("RGBA",(500,300)); ImageDraw.Draw(im).polygon([(50,250),(250,30),(450,250)],fill=(200,120,20,255)); im.save("/tmp/logo.png"); subprocess.run("ffmpeg -v error -y -f lavfi -i testsrc=s=720x1280:r=25:d=8 -f lavfi -i sine=d=8 -pix_fmt yuv420p -shortest /tmp/asl.mp4",shell=True,check=True)
class H(BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def o(s,d,c=200): b=d if isinstance(d,bytes) else json.dumps(d).encode(); s.send_response(c); s.send_header("Content-Length",str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s.o(open("/tmp/asl.mp4" if s.path.endswith("VID") else "/tmp/logo.png","rb").read())
    def do_POST(s):
        b=s.rfile.read(int(s.headers["Content-Length"])); m=s.path.split("/")[-1]; n[0]+=1
        if s.headers["Content-Type"].startswith("multipart"):
            p={k.decode():v.decode() for k,v in re.findall(rb'name="(\w+)"\r\n\r\n(.*?)\r\n',b[:6000],re.S)}
            i=b.index(b"\r\n\r\n",b.index(b"Content-Type: "))+4; e="png" if b"image/png" in b[:6000] else "mp4"; open(f"/tmp/chiq-{n[0]}.{e}","wb").write(b[i:b.rindex(b"\r\n--")]); p["fayl"]=f"/tmp/chiq-{n[0]}.{e}"; p["reply_markup"]=json.loads(p.get("reply_markup","{}"))
        else: p=json.loads(b)
        if m!="answerCallbackQuery": out.append((m,p,n[0]))
        s.o({"ok":True,"result":{"file_path":p["file_id"]} if m=="getFile" else {"message_id":n[0],**({"document":{"file_id":"VID","mime_type":"video/mp4","file_size":9}} if p.get("fayl","").endswith("mp4") and m=="sendDocument" else {"video":{"file_id":"V"}})}})
class SV(ThreadingHTTPServer): allow_reuse_address=True
def yoq():
    global api; api=SV(("127.0.0.1",8901),H); threading.Thread(target=api.serve_forever,daemon=True).start()
def uz(): api.shutdown(); api.server_close()
yoq()
rd=subprocess.Popen(["redis-server","--port","8902","--save","","--dir","/tmp"],stdout=subprocess.DEVNULL); time.sleep(1)
env=dict(os.environ,BOT_TOKEN=T,EGA_ID="7",TG_API="http://127.0.0.1:8901",REDIS_URL="redis://127.0.0.1:8902",PORT="8903",RENDER_EXTERNAL_URL="http://127.0.0.1:8903",PYTHONPATH="test",no_proxy="127.0.0.1",KARTA="")
os.environ["no_proxy"]="127.0.0.1"
jur=open("/tmp/jurnal.txt","w+"); bot=lambda: subprocess.Popen(["/usr/bin/env","python3","bot.py"],env=env,stderr=jur)
ag=lambda: [json.loads(l.split("AGENT ",1)[1]) for l in open("/tmp/jurnal.txt") if "AGENT {" in l]
def so(u,d=None):
    try:
        with urllib.request.urlopen(urllib.request.Request(u,data=d)) as r: return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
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
def rasm(c,n=1,usul="sendPhoto"): k=len(out); return kut(lambda:sum(m==usul and str(p.get("chat_id"))==str(c) for m,p,_ in out[k:])>=n,400)
def rss(): return int(re.search(r"VmHWM:\s+(\d+)",open(f"/proc/{b.pid}/status").read())[1])//1024
try:
    ok("soxta webhook rad etiladi",post({"message":{}},"x")==403)
    uz(); threading.Timer(4,yoq).start(); msg(5,"/start"); ok("suhbatda aloqa 4 soniya uzilsa ham javob keladi",len(out)>0); ok("salom, bot ekanini aytadi","avtomatik" in last(5)[1]["text"])
    btn(5,"buyurtma"); msg(5,"Choʻqqi <Mehmonxona>"); ok("nomdan soha topildi, 3 ta tiniq rasm birin-ketin keldi",rasm(5,3)); ok("tanlash tugmalari toʻgʻri",[p["reply_markup"]["inline_keyboard"][0][0]["callback_data"] for m,p,_ in out if m=="sendPhoto"]==["belgi:0","belgi:1","belgi:2"]); r1=open(last(5)[1]["fayl"],"rb").read(); print("   ",last(5)[1]["fayl"])
    ids=[str(i) for m,p,i in out if m=="sendPhoto"]; msg(8,"/buyurtma"); msg(8,"Bahor Kafe"); ok("boshqa mijoz navbatda qolib ketmaydi",kut(lambda:any(m=="sendPhoto" and str(p.get("chat_id"))=="8" for m,p,_ in out) and not all(any(m=="editMessageMedia" and p["message_id"]==i for m,p,_ in out) for i in ids),200)); btn(8,"logosiz")
    ok("uchala rasm oʻz oʻrnida videoga almashdi",kut(lambda:[p["message_id"] for m,p,_ in out if m=="editMessageMedia" and str(p["chat_id"])=="5"]==ids,600)); e=[p for m,p,_ in out if m=="editMessageMedia" and str(p["chat_id"])=="5"]
    ok("video tugmalari va izohi joyida",[p["reply_markup"]["inline_keyboard"][0][0]["callback_data"] for p in e]==["belgi:0","belgi:1","belgi:2"] and all("chizilyapti" not in p["media"] for p in e)); pr=subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width,height","-of","csv=p=0",e[0]["fayl"]],capture_output=True,text=True).stdout.strip(); ok("video tiniq: 1080x912",pr=="1080,912"); print("    video hajmi MB",[round(os.path.getsize(p["fayl"])/1e6,1) for p in e]); ok("tayyor boʻlgani aytildi",kut(lambda:"tayyor" in last(5)[1].get("text",""),20))
    msg(5,"nima bu"); ok("notoʻgʻri javob ushlanadi","PNG" in last(5)[1]["text"])
    btn(5,"yana:3"); rasm(5); ok("boshqa variantlar boshqacha",open(last(5)[1]["fayl"],"rb").read()!=r1); btn(5,"belgi:5"); ok("tanlovdan keyin matn soʻraladi","Qorbobo aytadigan" in last(5)[1]["text"])
    btn(5,"buyurtma"); msg(5,"Zanon"); ok("soha nomalum boʻlsa soʻraladi","Faoliyatingiz" in last(5)[1]["text"]); btn(5,"soha:kafe"); ok("soha tanlangach logotiplar",rasm(5)); k=len(out); btn(5,"yana:3"); btn(5,"yana:6"); btn(5,"yana:9"); rasm(5); ok("tez-tez bosilsa faqat oxirgisi keladi",[p["reply_markup"]["inline_keyboard"][0][0]["callback_data"] for m,p,_ in out[k:] if m=="sendPhoto"][:1]==["belgi:9"])
    ro=[p for m,p,_ in out if m=="setMyCommands"]; ok("buyruqlar roʻyxati Telegramga berildi",len(ro)>=2 and len(ro[0]["commands"])==6 and ro[1]["scope"]["chat_id"]==7)
    ok("roʻyxat qoidaga mos",all(re.fullmatch(r"[a-z0-9_]{1,32}",k["command"]) and 1<=len(k["description"])<=256 for k in ro[1]["commands"]))
    msg(6,"/buyurtma"); ok("/buyurtma","kompaniya nomini" in last(6)[1]["text"]); msg(6,"/narx"); ok("/narx nom sifatida olinmaydi","150 000" in last(6)[1]["text"])
    msg(6,"/namuna"); ok("/namuna: video hali yoʻq","tez orada" in last(6)[1]["text"]); msg(6,video={"file_id":"N"},caption="/namuna"); msg(7,video={"file_id":"N"},caption="/namuna"); msg(6,"/namuna"); ok("/namuna: faqat egasi qoʻyadi",last(6)[1].get("video")=="N" and "✓" in last(7)[1]["text"])
    msg(7,video={"file_id":"N2"}); nb=last(7)[1]["reply_markup"]["inline_keyboard"][0][0]["callback_data"]; ok("izohsiz video: bot tugma bilan soʻraydi",nb.startswith("namuna:")); btn(6,nb); msg(6,"/namuna"); ok("tugmani mijoz bosa olmaydi",last(6)[1].get("video")=="N"); btn(7,nb); msg(6,"/namuna"); ok("egasi bossa namuna almashadi",last(6)[0]=="copyMessage" and str(last(6)[1]["message_id"])==nb[7:])
    msg(7,document={"file_id":"D","mime_type":"video/mp4"},caption="/Namuna "); ok("fayl qilib yuborilsa ham boʻladi","✓" in last(7)[1]["text"]); msg(6,"/aloqa"); ok("/aloqa","Axrorga yetkazaman" in last(6)[1]["text"]); msg(6,"/xato"); msg(6,"/"); ok("nomaʼlum buyruqda roʻyxat","/bekor" in last(6)[1]["text"])
    msg(6,"/id"); ok("/id","6" in last(6)[1]["text"]); msg(6,"/bekor"); ok("/bekor","Bekor qilindi" in last(6)[1]["text"])
    msg(6,"/start"); k=[]
    for d in ("belgi:1","yasa","maqul","yana:3","logosiz","tayyormatn","soha:kafe","sohalar"): n0=len(out); btn(6,d); k.append(len(out)>n0)
    ok("eski tugmalar jim qolmaydi",all(k)); btn(6,"buyurtma"); btn(6,"yasa"); ok("eski tugma hozirgi qadamni eslatadi","kompaniya nomini" in last(6)[1]["text"])
    msg(6,"/start"); btn(6,"buyurtma"); msg(6,"Zanon"); msg(6,photo=[{"file_id":"C","file_size":9}]); ok("oʻz logotipi ham qabul qilinadi","Qorbobo aytadigan" in last(6)[1]["text"])
    btn(5,"buyurtma"); msg(5,"Choʻqqi <Mehmonxona>"); rasm(5)
    btn(5,"belgi:2"); time.sleep(2); ok("tanlangach ortiqcha chizish toʻxtaydi",subprocess.run(["pgrep","-f","logo3d.py varian[t]"],stdout=subprocess.DEVNULL).returncode==1); msg(5,"x"*301); ok("uzun matn rad etiladi","hozir 301" in last(5)[1]["text"])
    msg(5,"Qadrli mehmonlar! Yangi yil muborak, qishda sizni kutamiz"); ok("tekshiruv, HTML xavfsiz","&lt;Mehmonxona&gt;" in last(5)[1]["text"])
    ega=lambda f="": [(m,p,i) for m,p,i in out if str(p.get("chat_id"))=="7" and f in p.get("text","")+p.get("caption","")]
    def javob(i,**k): msg(7,reply_to_message={"message_id":i},**k)
    uz(); btn(5,"yasa"); btn(5,"yasa"); time.sleep(1); b.kill(); b.wait(); yoq(); b=bot(); print("    (bot yarim yoʻlda oʻchirib yoqildi)")
    t=kut(lambda:ega("logotip"),60); bu=ega("🆕"); ok("egasiga toʻliq buyurtma: nomi, soʻzi, logotipi",t and "&lt;Mehmonxona&gt;" in bu[-1][1]["text"] and "qishda sizni kutamiz" in bu[-1][1]["text"]); ok("buyurtma bir marta keldi",len(bu)==1); print("   ",ega("logotip")[-1][1]["fayl"])
    ok("tiniq 3D animatsiya egasiga va mijozga keldi",kut(lambda:ega("3D logotip animatsiyasi") and last(5)[0]=="sendAnimation",500)); btn(5,"buyurtma"); ok("jarayonda yangisi boshlanmaydi","jarayonda" in last(5)[1]["text"])
    javob(bu[-1][2],document={"file_id":"KATTA","mime_type":"video/mp4","file_size":30_000_000}); ok("20 MB dan katta video egasiga aytiladi","20 MB" in last(7)[1]["text"])
    k=len(out); javob(bu[-1][2],document={"file_id":"VID","mime_type":"video/mp4","file_size":9}); t=kut(lambda:last(5)[0]=="sendVideo",90); ok(f"mijozga NAMUNA nusxasi keldi ({t and round(t)} s)",t); nam=last(5)[1]["fayl"]
    ok("asl video toʻlovsiz ketmadi",not any(m=="copyMessage" and p["chat_id"]==5 for m,p,_ in out[k:]))
    btn(5,"tuzat"); msg(5,"Sekinroq gapirsin"); ok("oʻzgartirish egasiga boradi","Sekinroq" in ega("✏️")[-1][1]["text"])
    n0=sum(m=="sendVideo" and p.get("chat_id")=="5" for m,p,_ in out); javob(ega("✏️")[-1][2],video={"file_id":"VID","file_size":9}); ok("yangilangan namuna keldi",kut(lambda:sum(m=="sendVideo" and p.get("chat_id")=="5" for m,p,_ in out)>n0,90))
    btn(5,"maqul"); ok("egasiga toʻlov xabari",ega("ma’qulladi"))
    k=len(out); javob(ega("ma’qulladi")[-1][2],video={"file_id":"VID","file_size":9}); ok("toʻlov kutilayotganda ham asl video ketmaydi",not any(m=="copyMessage" for m,_,_ in out[k:]))
    msg(7,"Karta: ...",reply_to_message={"message_id":ega("ma’qulladi")[-1][2]}); ok("egasi javobi mijozga boradi",last(5)[0]=="copyMessage")
    msg(5,photo=[{"file_id":"C"}]); d=ega("chek yubordi")[-1][1]["reply_markup"]["inline_keyboard"][0][0]["callback_data"]
    k=len(out); btn(5,d); time.sleep(1); ok("mijoz toʻlovni oʻzi tasdiqlay olmaydi",len(out)==k)
    btn(7,d); btn(7,d); tol=lambda:[p for m,p,_ in out[k:] if m=="copyMessage" and p["chat_id"]==5 and "tayyor, rahmat" in p.get("caption","")]
    ok("toʻlovdan keyin asl video",kut(tol,60)); time.sleep(2); ok("video faqat bir marta yuborildi",len(tol())==1)
    msg(5,"/start"); ok("keyin yangi buyurtma mumkin","avtomatik" in last(5)[1]["text"])
    # agent: buyurtmani jurnaldan oladi, videoni o'zi yuklaydi
    msg(8,"/start"); btn(8,"buyurtma"); msg(8,"Zanon"); msg(8,photo=[{"file_id":"C","file_size":9}]); msg(8,"Salom 2027!"); btn(8,"yasa"); kut(lambda:any(a["nom"]=="Zanon" for a in ag()),30); a=[a for a in ag() if a["nom"]=="Zanon"][-1]
    ok("agentga toʻliq buyurtma",a["matn"]=="Salom 2027!" and a["oz_logotipi"] and not a["sinov"] and "/agent/8/" in a["manzil"]); ok("agent logotipni oladi",so(a["manzil"]+"/logo")==(200,open("/tmp/logo.png","rb").read()))
    ok("notoʻgʻri kalit rad etiladi",so(a["manzil"][:-3]+"abc",b"x")[0]==403 and so(a["manzil"][:-3]+"abc/logo")[0]==403); ok("mp4 boʻlmasa rad etiladi",so(a["manzil"],b"salom dunyo")[0]==415)
    so(a["manzil"]+"/xabar","limit tugadi".encode()); ok("agent egasiga xabar yozadi","limit tugadi" in ega("🤖 Agent,")[-1][1]["text"])
    so(a["manzil"]+"/belgi","video 123".encode())
    n1=len(ag()); so("http://127.0.0.1:8903/agent"); time.sleep(1); ok("ochiq buyurtma soʻrov boʻyicha qayta yoziladi",any(q["id"]==a["id"] and q["belgi"].endswith("video 123") and q["aytilgan"].endswith("limit tugadi") for q in ag()[n1:]))
    ok("agent videosi qabul qilindi",so(a["manzil"],open("/tmp/asl.mp4","rb").read())==(200,b"ok")); ok("mijozga NAMUNA nusxasi oʻzi ketdi",kut(lambda:last(8)[0]=="sendVideo",60)); ok("egasiga asl nusxasi keldi",ega("Agent tayyorladi"))
    btn(8,"tuzat"); msg(8,"Musiqa boshqa boʻlsin"); a2=ag()[-1]; ok("oʻzgartirish ham agentga boradi",a2["tur"]=="ozgartirish" and "Musiqa" in a2["istak"]); so(a2["manzil"],open("/tmp/asl.mp4","rb").read()); time.sleep(4); btn(8,"maqul"); ok("toʻlovdan oldin qayta yuklab boʻlmaydi",so(a["manzil"],open("/tmp/asl.mp4","rb").read())[0]==409)
    # so'kinish: birinchi marta ogohlantirish, ikkinchi marta blok
    msg(11,"/start"); btn(11,"odam"); k=len(out); msg(11,"jalab"); ok("soʻkinishga ogohlantirish, Axrorga bormaydi","Ogohlantirish" in last(11)[1]["text"] and not any(str(p.get("chat_id"))=="7" for _,p,_ in out[k:]))
    k=len(out); msg(11,"Narxi qancha?"); ok("ogohlantirishdan keyin oddiy xabar oʻtadi",any(m=="copyMessage" and p["chat_id"]==7 for m,p,_ in out[k:]))
    b.kill(); b.wait(); b=bot(); time.sleep(2); k=len(out); msg(11,photo=[{"file_id":"C"}],caption="сука <b>"); e=ega("Mijoz bloklandi"); ok("ikkinchisida bloklanadi (rasm izohi, bot qayta yoqilgandan keyin ham)","bloklandingiz" in last(11)[1]["text"] and len(e)==1 and "jalab" in e[0][1]["text"] and "сука &lt;b&gt;" in e[0][1]["text"])
    k=len(out); msg(11,"kechiring"); msg(11,"/start"); btn(11,"buyurtma"); btn(11,"ochir:11"); ok("bloklangan mijozga bot javob bermaydi, oʻzini ocha olmaydi",len(out)==k)
    o=e[0][1]["reply_markup"]["inline_keyboard"][0][0]["callback_data"]; btn(7,o); ok("egasi blokdan chiqaradi","Blokdan chiqarildingiz" in last(11)[1]["text"]); msg(11,"/start"); ok("keyin bot yana ishlaydi","avtomatik" in last(11)[1]["text"])
    msg(7,"jalab"); ok("egasi tekshirilmaydi","Ogohlantirish" not in last(7)[1]["text"])
    msg(12,"/start"); btn(12,"buyurtma"); msg(12,"ahmoq"); ok("buyurtma vaqtida ham tekshiriladi","Ogohlantirish" in last(12)[1]["text"]); msg(12,"Zanon"); ok("ogohlantirishdan keyin buyurtma davom etadi","Faoliyatingiz" in last(12)[1]["text"])
    J=lambda **k: subprocess.run(["redis-cli","-p","8902","set","h:13",json.dumps(dict({"q":"egada","id":"z1","nom":"Blokli","matn":"Salom","belgi":None},**k))],stdout=subprocess.DEVNULL)
    def royxat(): n=len(ag()); time.sleep(31); so("http://127.0.0.1:8903/agent"); time.sleep(1); return any(q["id"]=="z1" for q in ag()[n:])
    J(); subprocess.run(["redis-cli","-p","8902","set","blok:13","1"],stdout=subprocess.DEVNULL); ok("bloklangan mijoz buyurtmasi agentga bermaydi",not royxat()); J(tolangan=True); ok("toʻlagan boʻlsa beradi",royxat()); subprocess.run(["redis-cli","-p","8902","del","h:13"],stdout=subprocess.DEVNULL)
    # eski tartibda toʻlangan, videosiz qolgan buyurtma egasiga «toʻlangan» deb boradi
    subprocess.run(["redis-cli","-p","8902","set","h:9",json.dumps({"q":"kutish","id":"e1","nom":"Eski","matn":"Salom","belgi":None})],stdout=subprocess.DEVNULL); btn(7,"pul:9:e1")
    ok("eski toʻlangan buyurtma yoʻqolmaydi",kut(lambda:ega("(to‘langan)"),20)); javob(ega("(to‘langan)")[-1][2],video={"file_id":"VID","file_size":9}); ok("toʻlangan buyurtmaga asl video darhol boradi",kut(lambda:last(9)[0]=="copyMessage",20))
    print("bot xotirasi MB",rss()); subprocess.run(f"ffprobe -v error -show_entries stream=codec_name,width,height,duration -of csv=p=0 {nam}; ffmpeg -v error -y -ss 3 -i {nam} -frames:v 1 /tmp/n.jpg",shell=True)
finally: b.kill(); rd.kill()
