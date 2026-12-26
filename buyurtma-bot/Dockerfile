FROM python:3.13-slim AS qurish
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev
COPY logo3d.c /
RUN gcc -O3 -ffast-math -funroll-loops -shared -fPIC -o /chizuvchi.so /logo3d.c -lm

FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*
WORKDIR /app
RUN pip install --no-cache-dir pillow redis numpy opencv-python-headless
COPY . .
COPY --from=qurish /chizuvchi.so .
CMD ["python3", "bot.py"]
