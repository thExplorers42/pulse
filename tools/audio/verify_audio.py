"""Check every WAV in tools/out/audio: format, duration, peak, RMS, NaN/clipping, edge levels."""
import pathlib, wave, sys
import numpy as np
OUT = pathlib.Path(__file__).resolve().parent.parent / "out" / "audio"
bad = 0
print(f"{'file':18s} {'fmt':12s} {'dur s':>6s} {'peak dBFS':>9s} {'rms dBFS':>8s} {'start':>6s} {'end':>6s}  status")
for p in sorted(OUT.glob("*.wav")):
    with wave.open(str(p)) as w:
        fmt = f"{w.getframerate()}/{w.getnchannels()}ch/{8*w.getsampwidth()}b"
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768
        sr = w.getframerate()
    dur = len(x) / sr
    pk = 20 * np.log10(np.abs(x).max() + 1e-12); rms = 20 * np.log10(np.sqrt(np.mean(x**2)) + 1e-12)
    s0, s1 = abs(x[0]), abs(x[-1])
    issues = []
    if fmt != "44100/1ch/16b": issues.append("format")
    if not np.isfinite(x).all(): issues.append("NaN")
    if pk > -1.0: issues.append("peak>-1")
    if np.sum(np.abs(x) >= 0.9999) > 0: issues.append("clip")
    if p.name.startswith("amb") and pk > -30: issues.append("amb>-30")
    if not p.name.startswith("amb") and (s0 > 0.01 or s1 > 0.01): issues.append("edge-click")
    if p.name.startswith("amb"):
        seam = abs(x[-1] - x[0]) / (np.std(np.diff(x)) + 1e-12)
        if seam > 4: issues.append(f"seam{seam:.1f}")
    bad += bool(issues)
    print(f"{p.name:18s} {fmt:12s} {dur:6.3f} {pk:9.1f} {rms:8.1f} {s0:6.3f} {s1:6.3f}  {'OK' if not issues else ','.join(issues)}")
sys.exit(1 if bad else 0)
