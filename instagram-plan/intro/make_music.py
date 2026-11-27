"""Синтезирует простой бодрый бит (120 BPM, Am) для интро, без внешних семплов.
Использование: python3 make_music.py out.wav
"""
import sys
import wave
import numpy as np

SR = 44100
DUR = 12.0
BPM = 120
BEAT = 60 / BPM
N = int(SR * DUR)
t_all = np.arange(N) / SR
out = np.zeros(N)


def add(sig, start_s):
    i = int(start_s * SR)
    if i >= N:
        return
    n = min(len(sig), N - i)
    out[i:i + n] += sig[:n]


def kick():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = 140 * np.exp(-t * 25) + 45
    phase = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(phase) * np.exp(-t * 9) * 0.9


def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR)
    noise = np.random.default_rng(len(out)).standard_normal(n)
    hp = np.diff(noise, prepend=0)  # грубый high-pass
    t = np.arange(n) / SR
    return hp * np.exp(-t * (18 if not open_ else 9)) * 0.25


def note(freq, dur, wave_kind="saw", vol=0.22):
    n = int(dur * SR)
    t = np.arange(n) / SR
    if wave_kind == "saw":
        s = 2 * (t * freq % 1) - 1
    else:
        s = np.sin(2 * np.pi * freq * t)
    env = np.minimum(1, t / 0.01) * np.exp(-t * (3.5 if wave_kind == "saw" else 6))
    return s * env * vol


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


# Прогрессия Am - F - C - G (бар = 4 доли), 3 такта цикла по 2 раза
chords = [
    [57, 60, 64],  # Am
    [53, 57, 60],  # F
    [48, 52, 55],  # C
    [55, 59, 62],  # G
]
bass_roots = [45, 41, 36, 43]  # A2 F2 C2 G2

# Кик на каждую долю, хэт на восьмые, открытый хэт на "и" каждого такта
t = 0.0
step = 0
while t < DUR - 0.2:
    if t >= 0.25:  # небольшая пауза в начале, потом вход бита
        add(kick(), t)
    t += BEAT
    step += 1

for i in range(int(DUR / (BEAT / 2))):
    st = i * BEAT / 2
    if st < 0.5:
        continue
    add(hat(open_=(i % 2 == 1)), st)

# Бас и аккорды: по одному аккорду на такт (2 с)
BAR = 4 * BEAT
bar_idx = 0
while bar_idx * BAR < DUR:
    start = bar_idx * BAR
    if start >= 0.5:
        c = bar_idx % 4
        # бас восьмыми
        for k in range(8):
            add(note(midi(bass_roots[c]), BEAT / 2 * 0.9, "saw", 0.18), start + k * BEAT / 2)
        # аккорд (тёплая пэд-нота)
        for m in chords[c]:
            add(note(midi(m + 12), BAR * 0.95, "sin", 0.07), start)
    bar_idx += 1

# Арпеджио 16-ми на верхнем регистре, после вступления
sixteenth = BEAT / 4
arp_pattern = [0, 1, 2, 1]
k = 0
st = 2.7 * 1.0
while st < DUR - 0.5:
    c = int((st // BAR) % 4)
    tone = chords[c][arp_pattern[k % 4]] + 24
    add(note(midi(tone), sixteenth * 1.1, "sin", 0.09), st)
    st += sixteenth
    k += 1

# Лёгкий "риз" перед появлением имени (3.0–3.2 с)
riser_n = int(0.6 * SR)
rt = np.arange(riser_n) / SR
riser = np.sin(2 * np.pi * (300 + 1200 * rt / 0.6) * rt) * (rt / 0.6) * 0.08
add(riser, 2.6)

# Огибающая: быстрое появление и затухание в конце
fade_in = np.minimum(1, t_all / 0.3)
fade_out = np.clip((DUR - t_all) / 1.2, 0, 1)
out = out * fade_in * fade_out

# Нормализация и защита от клиппинга
peak = np.max(np.abs(out)) or 1
out = out / peak * 0.85

pcm = (out * 32767).astype("<i2")
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("ok", sys.argv[1], f"{DUR:.1f}s")
