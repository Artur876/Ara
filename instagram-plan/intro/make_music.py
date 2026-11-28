"""Синтезирует спокойную фоновую музыку для интро (80 BPM, A минор), без внешних семплов.
Мягкие пэды, редкие переборы, тёплый бас, без ударных.
Использование: python3 make_music.py out.wav
"""
import sys
import wave
import numpy as np

SR = 44100
DUR = float(__import__("os").environ.get("DUR", "12"))
BPM = 80
BEAT = 60 / BPM
BAR = 4 * BEAT
N = int(SR * DUR)
t_all = np.arange(N) / SR
out = np.zeros(N)


def add(sig, start_s):
    i = int(start_s * SR)
    if i >= N:
        return
    n = min(len(sig), N - i)
    out[i:i + n] += sig[:n]


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def pad(freq, dur, vol):
    """Мягкий пэд: две слегка расстроенные синусоиды, медленная атака и затухание."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * freq * 1.004 * t)
    env = np.minimum(1, t / 0.6) * np.exp(-t * 0.9)
    return s * env * vol


def pluck(freq, dur, vol):
    """Мягкая нота как клавиша пианино: синус + 2-я гармоника, быстрый спад."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 2 * t)
    env = np.minimum(1, t / 0.01) * np.exp(-t * 2.2)
    return s * env * vol


def bass(freq, dur, vol):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1, t / 0.05) * np.exp(-t * 1.6)
    return np.sin(2 * np.pi * freq * t) * env * vol


# Прогрессия Am - F - C - G, по одному аккорду на такт
chords = [
    [57, 60, 64],  # Am
    [53, 57, 60],  # F
    [48, 52, 55],  # C
    [55, 59, 62],  # G
]
bass_roots = [45, 41, 36, 43]  # A2 F2 C2 G2

# Пэды: аккорды на каждый такт, звучат мягко и длинно
bar_idx = 0
while bar_idx * BAR < DUR:
    start = bar_idx * BAR
    c = bar_idx % 4
    for m in chords[c]:
        add(pad(midi(m), BAR * 1.6, 0.05), start)
    add(bass(midi(bass_roots[c]), BAR * 1.2, 0.22), start)
    bar_idx += 1

# Редкий перебор пианино: по восьмой, через один такт, медленно и тихо
eighth = BEAT / 2
st = 0.8
k = 0
pattern = [0, 2, 1, 2, 0, 1, 2, 1]
while st < DUR - 0.8:
    c = int((st // BAR) % 4)
    tone = chords[c][pattern[k % len(pattern)] % 3] + 12
    add(pluck(midi(tone), 1.8, 0.11), st)
    st += eighth * 1.5  # не в каждую восьмую, а с паузами — спокойнее
    k += 1

# Плавное появление и затухание в конце
fade_in = np.clip(t_all / 1.2, 0, 1)
fade_out = np.clip((DUR - t_all) / 1.5, 0, 1)
out = out * fade_in * fade_out

# Нормализация до тихого уровня, чтобы не давить на голос
peak = np.max(np.abs(out)) or 1
out = out / peak * 0.5

pcm = (out * 32767).astype("<i2")
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("ok", sys.argv[1], f"{DUR:.1f}s")
