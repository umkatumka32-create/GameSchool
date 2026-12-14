"""Звуки без файлов: гул разговоров в школе (фон) и звук правильного ответа.

Всё синтезируется кодом при первом запуске и сохраняется в папку sounds/,
дальше загружается мгновенно. Если звука нет (нет колонок) — игра просто молчит.
"""
import io
import math
import os
import random
import struct
import wave

import pygame

CHATTER_SR = 11025          # частота для фонового гула
DING_SR = 22050             # частота для звука правильного ответа
_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")
_s = {"ok": False, "muted": False, "chatter": None, "ding": None, "channel": None, "level": 0.4}

# гласные: две главные частоты (форманты), по ним звук похож на речь
VOWELS = [(700, 1200), (500, 1800), (300, 2300), (500, 900), (350, 700)]


# ---------- синтез ----------
def _resonator(fc, bw, sr):
    r = math.exp(-math.pi * bw / sr)
    return 1 - r, 2 * r * math.cos(2 * math.pi * fc / sr), -r * r


def _voice(rng, seconds, f0_range):
    """Один 'говорящий': фразы из слогов с паузами между ними."""
    sr = CHATTER_SR
    n = int(seconds * sr)
    out = [0.0] * n
    rnd = rng.random
    f0 = rng.uniform(*f0_range)
    phase, i = 0.0, 0
    while i < n:
        for _ in range(rng.randint(3, 8)):                  # одна фраза
            length = int(rng.uniform(0.10, 0.22) * sr)
            f1, f2 = rng.choice(VOWELS)
            ga, a1a, a2a = _resonator(f1 * rng.uniform(0.9, 1.1), 90, sr)
            gb, a1b, a2b = _resonator(f2 * rng.uniform(0.9, 1.1), 140, sr)
            step = f0 * rng.uniform(0.85, 1.2) / sr
            amp = rng.uniform(0.5, 1.0)
            y1a = y2a = y1b = y2b = 0.0
            for k in range(min(length, n - i)):
                phase += step
                if phase >= 1:
                    phase -= 1
                x = (2 * phase - 1) * 0.8 + rnd() * 0.4 - 0.2
                ya = ga * x + a1a * y1a + a2a * y2a
                yb = gb * x + a1b * y1b + a2b * y2b
                y2a, y1a = y1a, ya
                y2b, y1b = y1b, yb
                out[i] = (0.7 * ya + yb) * math.sin(math.pi * k / length) ** 0.7 * amp
                i += 1
            if i >= n:
                break
        i += int(rng.uniform(0.3, 1.4) * sr)                # пауза между фразами
    return out


def _build_chatter(seconds=8, voices=6, fade=0.5):
    rng = random.Random(2024)
    extra = int(fade * CHATTER_SR)
    total = seconds * CHATTER_SR + extra
    mix = [0.0] * total
    pitches = [(95, 130), (100, 140), (180, 230), (200, 250), (250, 300), (170, 220)]
    for v in range(voices):
        voice = _voice(rng, total / CHATTER_SR, pitches[v % len(pitches)])
        gain = rng.uniform(0.6, 1.0)
        for j in range(total):
            mix[j] += voice[j] * gain
    n = seconds * CHATTER_SR                                # зацикливаем без щелчка
    out = mix[:n]
    for j in range(extra):
        a = j / extra
        out[j] = mix[j] * math.sin(a * math.pi / 2) + mix[n + j] * math.cos(a * math.pi / 2)
    peak = max(abs(v) for v in out) or 1
    return [v / peak * 0.8 for v in out]


def _build_ding():
    """Весёлый колокольчик: четыре ноты вверх (до-ми-соль-до)."""
    sr = DING_SR
    notes = [(523.25, 0.00), (659.25, 0.07), (783.99, 0.14), (1046.5, 0.21)]
    out = [0.0] * int(0.9 * sr)
    for freq, start in notes:
        s0 = int(start * sr)
        for k in range(len(out) - s0):
            t = k / sr
            env = min(1.0, t / 0.005) * math.exp(-t * 6)
            if t > 0.02 and env < 0.001:   # звук уже затух
                break
            tone = (math.sin(2 * math.pi * freq * t)
                    + 0.35 * math.sin(4 * math.pi * freq * t)
                    + 0.15 * math.sin(6 * math.pi * freq * t))
            out[s0 + k] += tone * env
    peak = max(abs(v) for v in out) or 1
    return [v / peak * 0.8 for v in out]


def _wav_bytes(samples, sr):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(struct.pack(f"<{len(samples)}h",
                                  *[int(max(-1, min(1, v)) * 32767) for v in samples]))
    return buf.getvalue()


def _load(name, builder, sr):
    """Берём готовый файл из sounds/, а если его нет — синтезируем и сохраняем."""
    path = os.path.join(_DIR, name)
    if os.path.exists(path):
        try:
            return pygame.mixer.Sound(path)
        except pygame.error:
            pass
    data = _wav_bytes(builder(), sr)
    try:
        os.makedirs(_DIR, exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
    except OSError:
        pass
    return pygame.mixer.Sound(file=io.BytesIO(data))


# ---------- что вызывает игра ----------
def init():
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        _s["chatter"] = _load("chatter_v1.wav", _build_chatter, CHATTER_SR)
        _s["ding"] = _load("ding_v1.wav", _build_ding, DING_SR)
        _s["ok"] = True
    except (pygame.error, OSError):
        _s["ok"] = False                  # звука нет — играем без него


def start_ambience():
    """Запустить фоновый гул (по кругу)."""
    if _s["ok"] and _s["channel"] is None:
        _s["channel"] = _s["chatter"].play(loops=-1)
        set_ambience(_s["level"])


def set_ambience(level):
    """Громкость фона 0..1 (тише, пока идёт общение)."""
    _s["level"] = level
    if _s["ok"] and _s["channel"] is not None:
        _s["channel"].set_volume(0 if _s["muted"] else level)


def play_correct():
    if _s["ok"] and not _s["muted"]:
        _s["ding"].set_volume(0.8)
        _s["ding"].play()


def toggle_mute():
    _s["muted"] = not _s["muted"]
    set_ambience(_s["level"])