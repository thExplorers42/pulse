#!/usr/bin/env python3
"""Synthesise the Pulse countdown film's music and SFX (sample-free, license-clean, deterministic).
  python3 make_audio.py <audio_dir>
Writes music/pulse_110_full.wav, music/pulse_110_kick.wav (140 s, 110 bpm, beat 1 at t=0),
sfx/heartbeat_fast.wav (118 bpm, 30 s), sfx/heartbeat_calm.wav (62 bpm, 24 s), sfx/hit_low.wav, sfx/resolve.wav.
All 48 kHz stereo 16-bit. Beat grid of the pulse: beat n at n*60/110 s exactly (aligned to the Lens metronome in render)."""
import sys, os, wave, numpy as np
SR = 48000; rng = np.random.default_rng(110)
D = sys.argv[1]; os.makedirs(f"{D}/music", exist_ok=True); os.makedirs(f"{D}/sfx", exist_ok=True)

def save(path, x, peak_db=-1.0):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1: x = np.stack([x, x], 1)
    x = x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    print(f"{path}  {len(x)/SR:.2f}s")

def env(n, a, d):  # attack/decay envelope, seconds
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

def lp(x, fc):  # one-pole low-pass
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x): s = (1 - a) * v + a * s; y[i] = s
    return y

def kick(f0=62, f1=44, dur=0.45, click=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 * 2.2 - f1) * np.exp(-t / 0.03)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.16)
    c = lp(rng.standard_normal(n), 2500) * env(n, 0.0005, 0.006) * click
    return body + c

def thump(f=48, dur=0.32, dec=0.09, amp=1.0):  # soft heartbeat thump (felt, not heard)
    n = int(dur * SR); t = np.arange(n) / SR
    fr = f * (1 + 0.6 * np.exp(-t / 0.02))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * env(n, 0.006, dec)   # harmonics so phones can hear it
    x += 0.5 * lp(rng.standard_normal(n), 320) * env(n, 0.004, dec * 0.5)
    return amp * x

def hat(dur=0.08):
    n = int(dur * SR); x = rng.standard_normal(n); x = x - lp(x, 6000)
    return x * env(n, 0.0008, 0.018) * 0.22

def shaker(dur=0.12):
    n = int(dur * SR); x = rng.standard_normal(n); x = lp(x - lp(x, 3000), 9000)
    return x * env(n, 0.012, 0.03) * 0.12

def place(buf, snd, t, pan=0.0):
    i = max(0, int(round(t * SR))); j = min(len(buf), i + len(snd))
    if i >= len(buf): return
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:j, 0] += snd[: j - i] * l * 1.414; buf[i:j, 1] += snd[: j - i] * r * 1.414

# ---- 110 bpm percussion pulse (no melody). Kick on every beat, soft hat on the off-beat, shaker 16ths at low level,
#      a quiet sub (A1, 55 Hz) breathing once per bar so it reads as music and not a click track.
BEAT = 60 / 110; L = 140.0; N = int(L * SR)
full = np.zeros((N, 2)); kickonly = np.zeros((N, 2))
K = kick(); H = hat(); S = shaker()
nb = int(L / BEAT)
for b in range(nb):
    t = b * BEAT
    acc = 1.0 if b % 4 == 0 else 0.78
    place(full, K * acc, t); place(kickonly, K * acc, t)
    place(full, H * (0.9 if b % 2 else 0.7), t + BEAT / 2, pan=0.25)
    for k in (1, 3): place(full, S * (0.8 + 0.2 * (b % 2)), t + k * BEAT / 4, pan=-0.3)
t = np.arange(N) / SR
bar = 4 * BEAT
sub = np.sin(2 * np.pi * 55 * t) * (0.5 - 0.5 * np.cos(2 * np.pi * (t % bar) / bar)) * 0.10
full[:, 0] += sub; full[:, 1] += sub
save(f"{D}/music/pulse_110_full.wav", full, -3.0)
save(f"{D}/music/pulse_110_kick.wav", kickonly, -3.0)

# ---- heartbeats: lub (stronger) then dub 0.28 x period later
def heartbeat(bpm, secs, amp_lub=1.0, amp_dub=0.6, f=58):
    n = int(secs * SR); buf = np.zeros((n, 2)); p = 60 / bpm; k = 0
    while k * p < secs:
        jit = rng.normal(0, 0.004)
        place(buf, thump(f, amp=amp_lub), k * p + jit)
        place(buf, thump(f * 1.12, dur=0.25, dec=0.07, amp=amp_dub), k * p + jit + min(0.30, 0.28 * p + 0.05))
        k += 1
    return buf
save(f"{D}/sfx/heartbeat_fast.wav", heartbeat(118, 30.0), -2.0)
save(f"{D}/sfx/heartbeat_calm.wav", heartbeat(62, 24.0, 0.9, 0.5, 52), -4.0)

# ---- low hit for the cut from the held frame to the live take (sub boom + air)
n = int(2.5 * SR); tt = np.arange(n) / SR
boom = np.sin(2 * np.pi * np.cumsum(38 + 40 * np.exp(-tt / 0.08)) / SR) * env(n, 0.004, 0.7)
air = lp(rng.standard_normal(n), 900) * env(n, 0.3, 0.5) * 0.15
save(f"{D}/sfx/hit_low.wav", boom + air, -3.0)

# ---- resolve: one warm open fifth (A3 + E4) swelling and fading, for the timer reaching 0:00
n = int(4.0 * SR); tt = np.arange(n) / SR
sw = np.minimum(1, tt / 0.6) * np.exp(-np.maximum(0, tt - 0.6) / 1.4)
tone = sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((220, 0.5), (329.63, 0.35), (440, 0.12), (110, 0.25)))
save(f"{D}/sfx/resolve.wav", tone * sw, -6.0)
