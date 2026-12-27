# Tabrik videosi buyurtma boti

Telegram bot: buyurtma oladi (nomi, logotipi, Qorbobo aytadigan so'z) va egasiga to'liq yuboradi.

Egasi uchun tartib:
1. Buyurtma keladi, shu bo'yicha Qorboboli video tayyorlanadi (HeyGen).
2. Videoni o'sha buyurtma xabariga **javob qilib**, fayl ko'rinishida yuboring (20 MB gacha). Mijozga NAMUNA yozuvli kichik nusxasi boradi.
3. Mijoz to'lab, chek yuborgach «Pul tushdi» tugmasini bosing. Asl video mijozga o'zi boradi.

«Tayyor videoni ko'rish» tugmasidagi video: videoni botga yuboring va chiqqan «Namuna qilib qo'y» tugmasini bosing.

Render'da Environment bo'limiga kiritiladi (hech qachon faylga yozmang):
- `BOT_TOKEN`: BotFather bergan token
- `EGA_ID`: egasining Telegram raqami (botga `/id` deb yozsa chiqadi)
- `KARTA`: ixtiyoriy, to'lov ma'lumoti
- `NARX`: ixtiyoriy, standart 150000

3D logotip: `gcc -O3 -ffast-math -funroll-loops -shared -fPIC -o chizuvchi.so logo3d.c -lm`, keyin `python3 logo3d.py animatsiya "Nomi" kafe 0 chiqish.mp4`.

Bot avval uchta tiniq rasm yuboradi, keyin har birini o'z joyida 1080x912 videoga almashtiradi (`rassom`): bepul serverda har video ~5 daqiqa chiziladi. Harflar 21 xil usulda keladi: nomlari `logo.py` dagi `KIRISH`, harakati `logo3d.py` dagi `YOL`. Uchlikdagi birinchisi doim tepadan, ikkinchisi uzoqdan, uchinchisi yondan (birinchi uchlikda doim yerni qo'porib chiqadi). Yer yorilishi (yoriqlar, muz bo'laklari) `Yer` ichida. Harflar ustidagi qor `qorla`, orqa manzara `manzara`, yog'ayotgan qor va uchqunlar `Bezak` ichida.

Haqoratli xabar: mijoz birinchi marta ogohlantiriladi, ikkinchi marta bloklanadi. Egasiga «Blokdan chiqarish» tugmali xabar boradi. So'zlar ro'yxati: `haqorat.py`, sinovi: `python3 test/haqorat.py`.

Sinov: `python3 test/sinov.py` (redis-server va ffmpeg kerak).
