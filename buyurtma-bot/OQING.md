# Tabrik videosi buyurtma boti

Telegram bot: buyurtma oladi, namuna yasaydi, to'lov egasi tomonidan tasdiqlangach tayyor videoni yuboradi.

Render'da Environment bo'limiga kiritiladi (hech qachon faylga yozmang):
- `BOT_TOKEN`: BotFather bergan token
- `EGA_ID`: egasining Telegram raqami (botga `/id` deb yozsa chiqadi)
- `KARTA`: ixtiyoriy, to'lov ma'lumoti
- `NARX`: ixtiyoriy, standart 150000

Sinov: `python3 test/sinov.py` (redis-server va ffmpeg kerak).
