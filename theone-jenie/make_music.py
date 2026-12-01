"""Elegant holiday bed: piano + strings + celesta + sleigh bells, 80 BPM, 21s (7 bars of 3s).
Usage: python3 make_music.py out.wav [lux]   ("lux" = no bells/pulse, softer and more elegant)
"""
import sys
import wave
import numpy as np

SR = 44100
BEAT = 60 / 80
BAR = BEAT * 4
DUR = 21.0
N = int(SR * DUR)
rng = np.random.default_rng(12)

def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)

def tt(d):
    return np.arange(int(SR * d)) / SR

def add(buf, sig, start):
    i = int(start * SR)
    j = min(len(buf), i + len(sig))
    if i < j:
        buf[i:j] += sig[: j - i]

def lp(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for k in range(len(x)):
        acc = (1 - a) * x[k] + a * acc
        y[k] = acc
    return y

def piano(m, vel=1.0, d=3.0):
    t = tt(d)
    f = hz(m)
    s = sum(a * np.sin(2 * np.pi * f * h * np.sqrt(1 + 0.0004 * h * h) * t) * np.exp(-t * (0.9 + 0.8 * h))
            for h, a in enumerate([1.0, 0.42, 0.2, 0.1, 0.05], start=1))
    return s * np.minimum(1, t / 0.004) * np.minimum(1, (d - t) / 0.3) * vel * 0.15

def celesta(m, vel=1.0, d=2.0):
    t = tt(d)
    f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 12) \
        + 0.15 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 8)
    return s * np.minimum(1, t / 0.002) * np.exp(-t * 2.2) * vel * 0.09

def strings(ms, d):
    t = tt(d)
    s = sum(2 * ((hz(m + det) * (1 + 0.003 * np.sin(2 * np.pi * 5.2 * t)) * t) % 1.0) - 1
            for m in ms for det in (-0.06, 0.0, 0.06))
    s = lp(s / (len(ms) * 3), 1100)
    return s * np.minimum(1, t / 0.9) * np.minimum(1, (d - t) / 0.8) * 0.16

def bells(v=1.0):
    t = tt(0.18)
    n = rng.standard_normal(len(t))
    n = n - lp(n, 6000)
    ring = sum(np.sin(2 * np.pi * f * t) for f in (5200, 6900, 8300)) / 3
    return (n * 0.6 + ring * 0.4) * np.exp(-t * 28) * 0.05 * v

def pulse():
    t = tt(0.6)
    f = 44 + 40 * np.exp(-t * 22)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.45

# C major, warm & festive: Cmaj7 - Am7 - Fmaj7 - G6 - Cmaj7 - Fmaj7 - Cmaj9 (end)
chords = [[48, 55, 59, 64, 67], [45, 52, 55, 60, 64], [41, 48, 52, 57, 60], [43, 50, 55, 59, 64],
          [48, 55, 59, 64, 67], [41, 48, 52, 57, 60], [48, 55, 62, 64, 71]]
pads = [[64, 67, 71, 72], [60, 64, 67, 69], [60, 64, 65, 69], [59, 62, 64, 67], [64, 67, 71, 72],
        [60, 64, 65, 69], [62, 64, 67, 71]]
mel = [(1, 0, 88), (1, 1, 86), (1, 2, 84), (1, 3, 81), (2, 0, 84), (2, 1.5, 81), (2, 2, 79),
       (3, 0, 83), (3, 1, 84), (3, 2, 86), (3, 3, 83), (4, 0, 84), (4, 2, 88), (5, 0, 84),
       (5, 1, 81), (5, 2, 84), (6, 0, 88), (6, 2, 91)]

LUX = len(sys.argv) > 2 and sys.argv[2] == "lux"
music, perc = np.zeros(N), np.zeros(N)
for b, (ch, pd) in enumerate(zip(chords, pads)):
    b0 = b * BAR
    last = b == len(chords) - 1
    add(music, piano(ch[0] - 12, 0.8, 4.5), b0)
    for k, idx in enumerate([1, 2, 3, 4, 3, 2]):
        if last and k > 3:
            break
        add(music, piano(ch[idx] + 12, 0.4, 2.5), b0 + BEAT * (0.5 + k * 0.5))
    add(music, strings(pd, BAR + (1.0 if not last else 0.1)), max(0, b0 - 0.3))
    if 1 <= b <= 5 and not LUX:
        add(perc, pulse(), b0)
        add(perc, pulse() * 0.55, b0 + BEAT * 2)
        for k in range(8):
            add(perc, bells(1.0 if k % 2 == 0 else 0.55), b0 + k * BEAT / 2)
for bar, beat, m in mel:
    add(music, celesta(m, 0.75 if LUX else 1.0), bar * BAR + beat * BEAT)
add(music, celesta(96, 0.8, 3.0), 0.1)            # opening twinkle
add(music, celesta(91, 0.6, 3.0), 0.35)

ir_t = tt(3.0)
ir = lp(rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 1.8), 6000)
ir /= np.sqrt(np.sum(ir ** 2))
nfft = 1 << (N + len(ir)).bit_length()
wet = np.fft.irfft(np.fft.rfft(music, nfft) * np.fft.rfft(ir, nfft), nfft)[:N]
d = int(SR * 0.019)
L = music + wet * 0.5 + perc
R = music + np.concatenate([np.zeros(d), wet[:-d]]) * 0.5 + perc
st = np.stack([L, R], 1)
fi, fo = int(SR * 0.3), int(SR * 2.2)
st[:fi] *= np.linspace(0, 1, fi)[:, None]
st[-fo:] *= (np.linspace(1, 0, fo) ** 2)[:, None]
st = np.tanh(st * 1.1)
st /= np.max(np.abs(st)) / 0.89
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
