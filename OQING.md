# Qorbobo 2027: avtomatik video (toʻxtatilgan)

Hozir ishlayotgani: maishiy texnika videolari, `texnika/OQING.md`.

1. Manzaralar tayyor: `manzaralar.py` da ochiq litsenziyali (CC0, public domain) rasmlar ro'yxati bor, agent ularni o'zi yuklaydi.
   O'z rasmingizni qo'shmoqchi bo'lsangiz, `manzaralar/` papkasiga qo'ying (tik, kamida 1080x1600), ular navbatda birinchi turadi.
2. Settings → Secrets and variables → Actions:
   - Secrets: `IG_TOKEN` (Instagram token)
   - Variables: `AGENT_YOQILGAN` = `ha` (avtomatik joylashni yoqadi)
3. Actions → «Yangi video» → Run workflow: video yasab, Releases'ga qo'yadi. Joylash belgilanmasa, Instagramga chiqmaydi.

Yoqilgandan keyin har kuni 17:43 da (Toshkent) bitta rasmdan video yasab joylaydi. 2027-01-14 dan keyin to'xtaydi.

## Musiqa
Rasmga qarab tanlanadi: hayrat (baland tog'lar), sokin (ko'l, dala), sehrli (o'rmon), bayram (uylar).
O'zingiz tanlamoqchi bo'lsangiz, rasm nomiga shu so'zni qo'shing (`tog-hayrat.jpg`) yoki
`musiqa/hayrat/` kabi papkaga o'z faylingizni qo'ying. Faqat ishlatishga ruxsati bor musiqani qo'ying.
Har bir manzaraning izohi `izohlar.py` da, o'zingiz qo'shgan rasmlarniki `izoh.txt` da. Tokenni hech qachon faylga yozmang.

## Yoqmagan video
Releases'da o'sha videoni oching, izohini `yaroqsiz` deb o'zgartiring: agent uni joylamaydi.
