"""Raw TTS WAV -> 44.1 kHz mono 16-bit, silence trimmed to ~60 ms, -16 LUFS, true peak <= -1 dBTP.
Writes tools/out/audio/vo_*.wav and voice-lines.json."""
import json, pathlib, re, subprocess, tempfile, wave
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "audio"; RAW = OUT / "raw"
SR = 44100; PAD = 0.060; TARGET = -16.0; TP_MAX = -1.2

def load(path):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR),
                          "-af", "aresample=filter_size=64:cutoff=0.97", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32).astype(np.float64)

def trim(x):
    win = int(0.01 * SR)
    env = np.sqrt(np.convolve(x * x, np.ones(win) / win, mode="same"))
    thr = max(env.max() * 10 ** (-45 / 20), 10 ** (-60 / 20))
    idx = np.where(env > thr)[0]
    a = max(0, idx[0] - int(PAD * SR)); b = min(len(x), idx[-1] + int(PAD * SR))
    y = x[a:b].copy()
    f = int(0.004 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    # pad with digital silence so speech onset/offset sits ~60 ms from each edge
    head = max(0, int(PAD * SR) - (idx[0] - a)); tail = max(0, int(PAD * SR) - (b - 1 - idx[-1]))
    return np.concatenate([np.zeros(head), y, np.zeros(tail)])

def limit(y, ceil_db=-1.6, look=0.005, rel=0.08):
    """Look-ahead peak limiter: per-sample gain = min over look-ahead window, smoothed release."""
    c = 10 ** (ceil_db / 20); n = int(look * SR)
    need = np.minimum(1.0, c / np.maximum(np.abs(y), 1e-9))
    pad = np.concatenate([need, np.ones(n)])
    from numpy.lib.stride_tricks import sliding_window_view
    g = sliding_window_view(pad, n + 1).min(axis=1)[:len(y)]
    a = np.exp(-1 / (rel * SR)); out = np.empty_like(g); cur = 1.0
    for i, v in enumerate(g):
        cur = v if v < cur else a * cur + (1 - a) * v
        out[i] = cur
    # attack smoothing over look-ahead (moving min already leads the peak)
    k = np.ones(n) / n
    sm = np.convolve(np.concatenate([out, np.ones(n)]), k, mode="full")[n:n + len(y)]
    return y * np.minimum(out, sm)

def write(path, y):
    pcm = np.clip(np.round(y * 32767), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

def measure(path):
    err = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    summ = err[err.rfind("Summary:"):]
    I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.inf]+) dBFS", summ).group(1))
    return I, tp

lines = json.loads((HERE / "vo_lines.json").read_text())
meta = {}
for name, text in lines.items():
    y = trim(load(RAW / f"{name}.wav"))
    out = OUT / f"{name}.wav"
    with tempfile.TemporaryDirectory() as td:
        t = pathlib.Path(td) / "t.wav"; write(t, y * 0.5); I, tp = measure(t)
    y = y * 0.5 * 10 ** ((TARGET - I) / 20)
    for _ in range(4):  # limit, re-measure, nudge until within 0.3 LU
        z = limit(y); write(out, z); I2, tp2 = measure(out)
        if abs(I2 - TARGET) < 0.3 and tp2 <= -1.0: break
        y = y * 10 ** ((TARGET - I2) / 20)
    y = z
    dur = round(len(y) / SR, 3)
    meta[f"{name}.wav"] = {"text": text, "duration_s": dur}
    print(f"{name:14s} {dur:6.2f}s  {I2:6.1f} LUFS  TP {tp2:5.1f} dBTP")
(OUT / "voice-lines.json").write_text(json.dumps(meta, indent=2) + "\n")
