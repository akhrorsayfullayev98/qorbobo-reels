#!/usr/bin/env bash
# Toza Linux mashinasida video yig'ish muhitini tayyorlaydi (HeyGen sandboxi uchun, taxminan 1 daqiqa). Keyin: ~/v/bin/python qorbobo-video/yig.py ...
set -e
cd "$(dirname "$0")/.."
[ -x ~/v/bin/python ] || python3 -m venv ~/v
~/v/bin/pip -q install numpy opencv-python-headless pillow ziglang
cd buyurtma-bot && ~/v/bin/python -m ziglang cc -O3 -ffast-math -funroll-loops -shared -fPIC -w -o chizuvchi.so logo3d.c -lm
~/v/bin/python -c "import logo3d; print('muhit tayyor')"
