# Qorbobo tabrik videosini yig'ish

Bitta ish papkasi (`ISH`) ichida bo'lishi kerak:
- `sozlama.json`: `{"nom": "Kompaniya nomi", "soha": "kafe", "variant": 4}` (soha va variant botdagi logotip bilan bir xil; `tepa`: yuqori qismning quyuqligi, standart 0.28; `yozuv`: pastdagi kichik belgi, masalan `SINOV`). Mijozning o'z logotipi bo'lsa: `"logo": "mijoz.png"` (rasm shu papkada), `variant` kerak emas
- `santa.mp4`: Qorbobo gapirgan video (tik, 9:16), `ovoz.mp3`: shu gapning ovozi
- `musiqa1.wav`, `musiqa2.wav`, `thud.mp3`, `uchqun.mp3`: musiqa va effektlar

Tartib: `ISH=papka python3 yig.py logo`, keyin `ovoz`, keyin `yig.py` (natija `tayyor.mp4`). Tekshirish: `yig.py kadr 270 9.0 9.4 30.2`.
Avval `buyurtma-bot/logo3d.c` yig'ilgan bo'lsin (`buyurtma-bot/OQING.md`).
