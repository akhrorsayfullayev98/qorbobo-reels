# Maishiy texnika videolari

Har bir texnikaga alohida Reels: qanday ishlaydi → qanday oʻrnatiladi → foydali tomonlari → ehtiyot choralari → keyingi video.
Har kuni 17:43 da (Toshkent) navbatdagi bitta tayyor video Instagramga chiqadi (`texnika_agenti.py`, «Texnika videosini joylash»).

- Navbat va tartib: `navbat.json`. Holat: Releases, teg `texnika-<slug>` (`tayyor`, `joylandi …`, `yaroqsiz`).
- **Yoqmagan video:** Releases'da oʻsha videoning izohini `yaroqsiz` deb oʻzgartiring, joylanmaydi.
- **Hammasini toʻxtatish:** Actions → «Texnika videosini joylash» → Disable workflow.

## Fayllar
`asos.js` chizish vositalari, `vaqt.py` vaqtlar, `tovush.py` musiqa va effektlar, `yasa.py` yigʻish (hammasi umumiy).
`<slug>/`: `matn.txt` ovoz matni, `vaqt.json`, `chizma.js` (NOM va texnika chizmasi), `sahna.js` sahnalar va yozuvlar, `effekt.py`, `izoh.txt`.
Namuna: `kir-yuvish-mashinasi/`. Undagi `person`, `hand`, `socket`, `cloth`, `label` kabi vositalarni yangi videoga koʻchirish mumkin.

## Yangi video
1. Maʼlumotni ishlab chiqaruvchi qoʻllanmalaridan tekshiring. Gaz va elektrga ulash, freon ishlari: faqat usta.
2. `matn.txt`: 900–1000 belgi. Ovoz: ElevenLabs «Akmal», `eleven_v4`. «filtr» ovozga «filtir» deb yoziladi.
3. `vaqt.json`: `{"len": ovoz uzunligi, "tail": 1.5, "gaps": [[boʻlim orasidagi jimlik oʻrtasi, 0.6–0.8], …]}`. Sahnalarda vaqt `S(ovozdagi soniya)` bilan yoziladi.
4. `python yasa.py <slug> kadr …` bilan kadrlarni koʻring, keyin `python yasa.py <slug> toliq ovoz.mp3`.
5. Actions → «Texnika videosini qabul qilish»: slug va videoning HeyGen havolasi. Video navbatga tushadi.
