"""Procedural SFX for First Response (CPR training sim). 44.1 kHz mono 16-bit WAV.
Gentle, premium palette: soft bells, wood ticks, low thuds. Pure numpy, deterministic seeds.
Usage: nice -n 10 python3.14 sfx_synth.py   -> tools/out/audio/sfx_*.wav, amb_room.wav"""
import pathlib, wave
import numpy as np

SR = 44100
OUT = pathlib.Path(__file__).resolve().parent.parent / "out" / "audio"
rng = np.random.default_rng(7)


def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def env_ad(dur, attack, decay_tau):
    t = t_axis(dur)
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    a = 0.5 - 0.5 * np.cos(np.pi * a)  # smooth attack
    return a * np.exp(-np.maximum(t - attack, 0) / decay_tau)


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x):
        s = (1 - a) * v + a * s; y[i] = s
    return y


def onepole_hp(x, fc):
    return x - onepole_lp(x, fc)


def bandnoise(dur, lo, hi, seed=None):
    r = np.random.default_rng(seed) if seed is not None else rng
    n = int(dur * SR)
    spec = np.fft.rfft(r.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    spec *= ((f >= lo) & (f <= hi)) * 1.0
    # soft spectral edges
    spec *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    x = np.fft.irfft(spec, n)
    return x / (np.abs(x).max() + 1e-12)


def bell(freq, dur=1.6, decay=0.5, bright=1.0):
    """Sine + inharmonic partials at 2.76x and 5.4x; upper partials decay faster."""
    t = t_axis(dur)
    x = np.sin(2 * np.pi * freq * t) * np.exp(-t / decay)
    x += 0.32 * bright * np.sin(2 * np.pi * freq * 2.76 * t + 0.3) * np.exp(-t / (decay * 0.45))
    x += 0.12 * bright * np.sin(2 * np.pi * freq * 5.4 * t + 1.1) * np.exp(-t / (decay * 0.22))
    att = np.clip(t / 0.003, 0, 1)
    return x * att


def woodblock(freq=520, dur=0.1, decay=0.018):
    t = t_axis(dur)
    tri = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * freq * t))
    x = tri * np.exp(-t / decay)
    x += 0.35 * np.sin(2 * np.pi * freq * 2.3 * t) * np.exp(-t / (decay * 0.5))
    click = bandnoise(dur, 1500, 6000, seed=3) * np.exp(-t / 0.0025) * 0.25
    return onepole_lp(x + click, 4500) * np.clip(t / 0.0015, 0, 1)


def thud(freq=95, dur=0.15, pitch=1.0, seed=11):
    t = t_axis(dur)
    f = freq * pitch * (1 + 0.35 * np.exp(-t / 0.02))  # tiny downward pitch drop
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.045)
    n = onepole_lp(onepole_lp(bandnoise(dur, 30, 2000, seed=seed), 380 * pitch), 380 * pitch)
    n = n / (np.abs(n).max() + 1e-12) * np.exp(-t / 0.03) * 0.45
    return (body + n) * np.clip(t / 0.003, 0, 1)


def place(buf, x, at):
    i = int(at * SR); j = min(len(buf), i + len(x)); buf[i:j] += x[: j - i]
    return buf


def finish(x, peak_db, fade_in=0.002, fade_out=0.02):
    x = x - np.mean(x)
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    if fi: x[:fi] *= np.linspace(0, 1, fi) ** 2
    if fo: x[-fo:] *= np.linspace(1, 0, fo) ** 2
    return x / (np.abs(x).max() + 1e-12) * 10 ** (peak_db / 20)


def write(name, x):
    pcm = np.clip(np.round(x * 32767), -32768, 32767).astype("<i2")
    with wave.open(str(OUT / name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())




def main():
    OUT.mkdir(parents=True, exist_ok=True)

    # metronome tick: soft wood block
    write("sfx_tick.wav", finish(woodblock(520, 0.1, 0.018), -9, fade_out=0.01))

    # compression thud + ±3% variants
    p = thud(95, 0.15)
    write("sfx_press.wav", finish(p, -6, fade_out=0.03))
    write("sfx_press2.wav", finish(thud(95, 0.15, pitch=1.03, seed=12), -6, fade_out=0.03))
    write("sfx_press3.wav", finish(thud(95, 0.15, pitch=0.97, seed=13), -6, fade_out=0.03))

    # lock-in: warm rising two-note chime (G5 -> C6 is a perfect fourth, sounds 'resolved')
    buf = np.zeros(int(0.6 * SR))
    place(buf, onepole_lp(bell(784, 0.6, 0.18, 0.6), 5000) * 0.8, 0.0)
    place(buf, onepole_lp(bell(1046.5, 0.48, 0.2, 0.6), 5000), 0.11)
    write("sfx_lock.wav", finish(buf, -6, fade_out=0.08))

    # drift: soft low blip with slight downward glide
    t = t_axis(0.25)
    f = 330 * (1 - 0.12 * t / 0.25)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.15 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    x *= env_ad(0.25, 0.012, 0.07)
    write("sfx_drift.wav", finish(onepole_lp(x, 2500), -9, fade_out=0.05))

    # ghost hands: airy shimmer/whoosh
    d = 0.8; t = t_axis(d)
    air = bandnoise(d, 1800, 9000, seed=21)
    swell = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6
    sweep = np.zeros_like(t)
    for k, f0 in enumerate([1568, 2093, 2637, 3136]):
        trem = 0.5 + 0.5 * np.sin(2 * np.pi * (5 + k) * t + k)
        sweep += np.sin(2 * np.pi * f0 * t * (1 + 0.04 * t)) * trem * 0.25
    x = (air * 0.55 + sweep * 0.45) * swell
    write("sfx_ghost.wav", finish(onepole_lp(x, 8000), -12, fade_in=0.02, fade_out=0.15))

    # marker stroke: band-limited noise, scribble amplitude modulation
    d = 0.5; t = t_axis(d)
    n = bandnoise(d, 1200, 7000, seed=31)
    strokes = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 7.5 * t + 2.0 * np.sin(2 * np.pi * 1.3 * t)))
    grain = 0.8 + 0.2 * bandnoise(d, 20, 120, seed=32)
    shape = np.clip(t / 0.03, 0, 1) * np.clip((d - t) / 0.12, 0, 1)
    write("sfx_draw.wav", finish(n * strokes * grain * shape, -14, fade_out=0.05))

    # content arrives: rising swell into a soft bell
    d = 1.4; t = t_axis(d)
    sw_t = 0.55
    sw = bandnoise(d, 300, 5000, seed=41)
    cutoff_env = np.clip(t / sw_t, 0, 1)
    sw_lo = onepole_lp(sw, 900); sw_hi = onepole_lp(sw, 4000)
    swell = (sw_lo * (1 - cutoff_env) + sw_hi * cutoff_env) * (np.clip(t / sw_t, 0, 1) ** 2) * np.exp(-np.maximum(t - sw_t, 0) / 0.06)
    pad = np.sin(2 * np.pi * 392 * t) * 0.2 * (np.clip(t / sw_t, 0, 1) ** 2) * np.exp(-np.maximum(t - sw_t, 0) / 0.25)
    buf = swell * 0.35 + pad
    place(buf, bell(1174.7, d - sw_t, 0.35, 0.7) * 0.8, sw_t)
    write("sfx_arrive.wav", finish(onepole_lp(buf, 7000), -8, fade_in=0.01, fade_out=0.15))

    # UI select: crisp soft click
    d = 0.08; t = t_axis(d)
    x = np.sin(2 * np.pi * 1800 * t) * np.exp(-t / 0.008) + 0.6 * np.sin(2 * np.pi * 900 * t) * np.exp(-t / 0.014)
    x += bandnoise(d, 2000, 8000, seed=51) * np.exp(-t / 0.002) * 0.3
    write("sfx_select.wav", finish(x * np.clip(t / 0.001, 0, 1), -10, fade_out=0.01))

    # UI hover: very quiet tick
    d = 0.05; t = t_axis(d)
    x = np.sin(2 * np.pi * 2400 * t) * np.exp(-t / 0.005) + bandnoise(d, 3000, 9000, seed=52) * np.exp(-t / 0.0015) * 0.2
    write("sfx_hover.wav", finish(x * np.clip(t / 0.0008, 0, 1), -24, fade_out=0.01))

    # right: bright bell ding (E6 + gentle octave-fifth sparkle)
    d = 0.9
    x = bell(1318.5, d, 0.3, 1.0) + 0.25 * bell(1975.5, d, 0.18, 0.5)
    write("sfx_right.wav", finish(onepole_lp(x, 9000), -6, fade_out=0.12))

    # wrong: soft low two-tone "uh-uh" (descending minor third, rounded)
    buf = np.zeros(int(0.45 * SR))
    for at, f0 in [(0.0, 233.1), (0.2, 196.0)]:
        dd = 0.22 if at == 0 else 0.25; tt = t_axis(dd)
        tone = np.sin(2 * np.pi * f0 * tt) + 0.25 * np.sin(4 * np.pi * f0 * tt) + 0.08 * np.sin(6 * np.pi * f0 * tt)
        e = np.clip(tt / 0.015, 0, 1) * np.clip((dd - tt) / 0.06, 0, 1)
        place(buf, onepole_lp(tone * e, 1500), at)
    write("sfx_wrong.wav", finish(buf, -12, fade_out=0.04))

    # finale: 4 bell bursts rising (C6 E6 G6 C7), 0.28 s apart, shimmer tail
    d = 2.2; buf = np.zeros(int(d * SR))
    for k, f0 in enumerate([1046.5, 1318.5, 1568.0, 2093.0]):
        b = bell(f0, d - k * 0.28, 0.45 + 0.1 * k, 0.8) + 0.3 * bell(f0 / 2, d - k * 0.28, 0.5, 0.3)
        place(buf, b * (0.75 + 0.08 * k), k * 0.28)
    t = t_axis(d)
    shimmer = bandnoise(d, 4000, 12000, seed=61) * 0.12
    shimmer *= np.clip((t - 0.7) / 0.5, 0, 1) * np.exp(-np.maximum(t - 1.2, 0) / 0.45)
    shimmer *= 0.6 + 0.4 * np.sin(2 * np.pi * 11 * t)
    write("sfx_finale.wav", finish(onepole_lp(buf, 10000) + shimmer, -5, fade_out=0.3))

    # room tone: 12 s seamless loop (circular FFT noise => wraps without a seam)
    d = 12.0; n = int(d * SR)
    spec = np.fft.rfft(np.random.default_rng(71).standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    shape = 1 / np.sqrt(np.maximum(f, 20)) * (1 / (1 + (f / 2500) ** 2)) * (1 / (1 + (40 / np.maximum(f, 1)) ** 4))
    hum = np.exp(-((f - 120) / 25) ** 2) * 0.6 * shape.max() * 0.15  # faint HVAC body
    x = np.fft.irfft(spec * (shape + hum), n)
    # slow 'air' breathing with integer cycles over the loop so it stays seamless
    tt = np.arange(n) / SR
    x *= 1 + 0.12 * np.sin(2 * np.pi * (2 / d) * tt) + 0.06 * np.sin(2 * np.pi * (5 / d) * tt + 1)
    x = x - x.mean()
    write("amb_room.wav", x / np.abs(x).max() * 10 ** (-33 / 20))


if __name__ == "__main__":
    main()
