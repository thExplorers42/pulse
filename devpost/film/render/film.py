#!/usr/bin/env python3
"""Pulse countdown film: measure the raw take, plan the cut, render. One continuous take, no speed changes.

  python3 film.py measure TAKE [--out events.json]             find every Lens event by matching the Lens's own audio clips
  python3 film.py plan    [--events events.json]                print the cut and every placement (nominal events if none)
  python3 film.py render  TAKE OUTDIR [--events events.json] [--preview]
  python3 film.py selftest WORKDIR                              build a fake take from the Lens clips at nominal times, then measure + render --preview

Needs numpy and ffmpeg (with libx264). Paths: this file sits in render/; audio in ../audio, Lens clips in LENS_AUDIO
(default ../../../First Response/Assets/Audio, or $LENS_AUDIO), overlays in ./overlays (from build_overlays.py).
Times: L = seconds after Lens start (sfx_arrive onset). F = film seconds. The take plays uncut: F = L + HOLD.
events.override.json next to events.json (same keys, L seconds) wins over detection for any key it sets."""
import json, math, os, shutil, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(HERE, "..", "audio")
LENS = os.environ.get("LENS_AUDIO", os.path.join(HERE, "lens_audio") if os.path.isdir(os.path.join(HERE, "lens_audio"))
                      else os.path.join(HERE, "..", "..", "..", "First Response", "Assets", "Audio"))
OV = os.path.join(HERE, "overlays")
BEAT = 60 / 110

# ------------------------------------------------------------------ film constants (F seconds)
HOLD = 13.0           # v3: the pain hook (collapse, the number, the question) over the held L0 frame; the take starts at F = HOLD
T0 = 6.0              # timer leaves 2:00 here, right after "everyone... freezes"
ZERO = T0 + 120.0     # timer reads 0:00 (F 121.0)
FREEZE = 1.5          # take keeps running this long after 0:00 (gold 0:00 + resolve)
MONT = 14.5           # built-with-CLAD montage
CARD = 4.0            # Pulse name card
TAKE_LEN = ZERO + FREEZE - HOLD            # 112.5 s of take, L 0 .. 112.5
VIS = 17.0                                  # v3 vision beat: slow-motion ghost demo + mission line
V0 = ZERO + FREEZE                          # vision start
M0 = V0 + VIS                               # montage start
C0 = M0 + MONT                              # card start, F 137.0
TOTAL = C0 + CARD                           # 141.0 s

# Lens clips that mark events, in the order they happen in the operator's take. (key, clip, nominal L, search window after previous)
EVENTS = [
    ("arrive", "sfx_arrive", 0.0, 30.0), ("greet", "vo_greet", 4.6, 8), ("watch1", "vo_watch", 10.0, 9),
    ("yourturn1", "vo_yourturn", 18.6, 12), ("good1", "vo_good", 26.3, 14), ("arms", "vo_arms", 29.6, 10),
    ("faster", "vo_faster", 37.0, 14), ("triage1", "vo_triage", 43.0, 16), ("wrong", "vo_wrong", 49.5, 20),
    ("finale", "vo_finale", 73.5, 45), ("watch2", "vo_watch", 84.0, 20), ("yourturn2", "vo_yourturn", 92.6, 12),
    ("good2", "vo_good", 97.7, 14), ("triage2", "vo_triage", 113.0, 18),
]
OPTIONAL = {"faster", "wrong", "good2", "triage2", "watch2", "yourturn2"}
NOMINAL = {k: t for k, _, t, _ in EVENTS}
NOMINAL.update({"tick1": 10.0 + BEAT, "tick2": 84.0 + BEAT})
SR = 8000


def sh(cmd, **kw):
    print("+", cmd if isinstance(cmd, str) else " ".join(cmd)[:300], flush=True)
    return subprocess.run(cmd, check=True, shell=isinstance(cmd, str), **kw)


def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout.strip())


def pcm(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def ncc_peak(x, tpl, lo, hi):
    """Best normalised cross-correlation of tpl inside x[lo:hi + len(tpl)]. Returns (sample, score)."""
    lo, hi = max(0, lo), min(len(x) - len(tpl), hi)
    if hi <= lo: return None, 0.0
    seg = x[lo:hi + len(tpl)]
    n = 1 << int(math.ceil(math.log2(len(seg) + len(tpl))))
    c = np.fft.irfft(np.fft.rfft(seg, n) * np.conj(np.fft.rfft(tpl, n)), n)[: len(seg) - len(tpl) + 1]
    cs = np.concatenate([[0], np.cumsum(seg ** 2)])
    energy = np.sqrt(np.maximum(cs[len(tpl):] - cs[: -len(tpl)], 1e-12)) * np.sqrt(np.sum(tpl ** 2))
    r = c / energy
    i = int(np.argmax(r))
    return lo + i, float(r[i])


def measure(take, out):
    x = pcm(take)
    found, prev, notes = {}, 0.0, []
    for key, clip, nom, win in EVENTS:
        tpl = pcm(os.path.join(LENS, clip + ".wav"))
        tpl = tpl[: int(min(len(tpl), 2.5 * SR))]                    # the first 2.5 s is plenty, and robust to clipped tails
        base = found["arrive"] if "arrive" in found else 0.0
        lo = int((prev + 0.3) * SR)
        hi = int((prev + win * 1.8) * SR) if key != "arrive" else int(win * SR)   # takes run slower than nominal under load
        i, r = ncc_peak(x, tpl, lo, hi)
        ok = i is not None and r >= 0.45
        if ok:
            found[key] = i / SR; prev = found[key]
        notes.append(f"{key:10s} {clip:12s} take {i / SR if i is not None else float('nan'):8.3f} s  score {r:.2f}  {'ok' if ok else 'MISSING'}")
    if "arrive" not in found: sys.exit("could not find sfx_arrive (Lens start). Set it in events.override.json: {\"OFF\": <take seconds>}")
    OFF = found["arrive"]
    ev = {"OFF": round(OFF, 3)}
    for k, v in found.items(): ev[k] = round(v - OFF, 3)
    # metronome phase: first sfx_tick after each vo_watch (the demo starts the metronome with beatClock = 0)
    tick = pcm(os.path.join(LENS, "sfx_tick.wav"))
    for w, k in (("watch1", "tick1"), ("watch2", "tick2")):
        if w in ev:
            a = int((OFF + ev[w] + 0.2) * SR)
            i, r = ncc_peak(x, tick, a, a + int(1.2 * SR))
            if i is not None and r > 0.3: ev[k] = round(i / SR - OFF, 3)
            notes.append(f"{k:10s} sfx_tick     L {ev.get(k, float('nan')):8.3f}   score {r:.2f}")
    print("\n".join(notes))
    json.dump(ev, open(out, "w"), indent=1); print("wrote", out)
    return ev


def load_events(path):
    ev = dict(NOMINAL); ev["OFF"] = 0.0; ev["_nominal"] = True
    if path and os.path.exists(path):
        ev.update(json.load(open(path))); ev["_nominal"] = False
        o = os.path.join(os.path.dirname(os.path.abspath(path)), "events.override.json")
        if os.path.exists(o): ev.update(json.load(open(o))); print("override:", o)
    return ev


def plan(ev):
    """Every placement in F seconds. Returns dict with vo, sfx, music, ducks, take window, warnings."""
    vo = json.load(open(os.path.join(AUDIO, "vo", "lines.json")))["lines"]
    D = {k: v["dur"] for k, v in vo.items()}
    LD = {c: dur(os.path.join(LENS, c + ".wav")) for c in ("vo_greet", "vo_watch", "vo_yourturn", "vo_good", "vo_arms",
                                                         "vo_faster", "vo_triage", "vo_finale", "vo_wrong")}
    F = lambda L: L + HOLD
    W, P = [], {}
    # hook, over black and the held L0 frame
    P["c01"] = 0.6
    P["c02"] = P["c01"] + D["c01"] + 1.0
    # c03 + c04 must finish before the ghost demo starts (vo_watch #1)
    demo = F(ev["watch1"])
    P["c04"] = demo - 0.25 - D["c04"]
    P["c03"] = max(P["c02"] + D["c02"] + 0.35, P["c04"] - 0.25 - D["c03"])
    if P["c03"] + D["c03"] > P["c04"] - 0.1: W.append("c03 runs into c04: shorten the hook or start the take earlier")
    # c05 between vo_watch #1 and vo_yourturn #1
    P["c05"] = F(ev["watch1"]) + LD["vo_watch"] + 0.2
    if P["c05"] + D["c05"] > F(ev["yourturn1"]) - 0.1:
        P["c05"] = F(ev["yourturn1"]) - 0.15 - D["c05"]
        W.append("c05 overlaps the tail of vo_watch #1 (ducked)")
    # c06 at the drift: after vo_arms, before vo_faster
    P["c06"] = F(ev["arms"]) + LD["vo_arms"] + 0.3
    if "faster" in ev and P["c06"] + D["c06"] > F(ev["faster"]) - 0.1:
        P["c06"] = F(ev["faster"]) - 0.15 - D["c06"]
        W.append("c06 overlaps the tail of vo_arms (ducked)")
    # c07 after the finale line; c08 over the replayed demo; c09 lands on 0:00
    P["c07"] = F(ev["finale"]) + LD["vo_finale"] + 0.4
    if "watch2" in ev:
        P["c08"] = max(F(ev["watch2"]) + 0.8, P["c07"] + D["c07"] + 0.4)
        if "yourturn2" in ev and P["c08"] + D["c08"] > F(ev["yourturn2"]) - 0.1: W.append("c08 runs into vo_yourturn #2")
    else:
        P["c08"] = P["c07"] + D["c07"] + 0.6; W.append("no Try again replay found: c08 placed after c07")
    P["c09"] = ZERO - 0.25 - D["c09"]
    # v3.1: keep the narrator present through the long Lens stretches
    if "triage1" in ev: P["c15"] = F(ev["triage1"]) - 0.3 - D["c15"]
    if "wrong" in ev: P["c16"] = F(ev["wrong"]) + LD["vo_wrong"] + 0.3
    P["c17"] = P["c08"] + D["c08"] + 0.4
    if P["c08"] + D["c08"] > P["c09"] - 0.3: W.append("c08 collides with c09")
    # montage + card
    P["c14"] = V0 + 2.0
    P["c10"], P["c11"], P["c12"] = M0 + 0.4, M0 + 3.8, M0 + 7.8
    P["c13"] = C0 + 0.5
    for a, b in zip(sorted(P, key=P.get), sorted(P, key=P.get)[1:]):
        if P[a] + D[a] > P[b] - 0.05: W.append(f"{a} overlaps {b}")
    if P["c12"] + D["c12"] > C0 + 0.2: W.append("c12 runs past the montage")
    # take window: stop before the second triage would start
    take_end = TAKE_LEN
    if "triage2" in ev and ev["triage2"] - 0.15 < take_end:
        take_end = ev["triage2"] - 0.15
        W.append(f"take ends at L {take_end:.2f} (triage #2), last frame held {TAKE_LEN - take_end:.2f} s")
    # Lens-audio ducks (F windows, gain)
    ducks = [(F(ev["greet"]) - 0.05, demo - 0.05, 0.12)]   # greeting caption stays readable; narration carries it
    for k in ("c05", "c06", "c07"): ducks.append((P[k] - 0.1, P[k] + D[k] + 0.1, 0.63))
    ducks.append((P["c08"] - 0.15, P["c08"] + D["c08"] + 0.1, 0.12))   # replayed demo line was already heard once
    ducks.append((P["c09"] - 0.15, ZERO, 0.45))
    for k, gk in (("c15", 0.63), ("c16", 0.5), ("c17", 0.3)):
        if k in P: ducks.append((P[k] - 0.1, P[k] + D[k] + 0.1, gk))
    # music: 110 bpm pulse aligned to the Lens metronome. grid1 from tick1, grid2 from tick2
    t1 = F(ev.get("tick1", ev["watch1"] + BEAT))
    on1 = t1 + math.ceil((F(ev["yourturn1"]) - t1) / BEAT) * BEAT                    # first beat at/after "Your hands now"
    lock1 = F(ev["good1"]) if "good1" in ev else on1 + 8 * BEAT
    end1 = F(ev["finale"])
    mus = [dict(stem="pulse_110_kick", start=on1, until=end1 + 1.5, gain=[(on1, 0.22), (F(ev.get("triage1", ev["finale"] - 30)) - 1, 0.13)]),
           dict(stem="pulse_110_full", start=on1, until=F(ev.get("triage1", ev["finale"] - 30)) + 0.5, gain=[(on1, 0.0), (lock1, 0.24)])]
    if "watch2" in ev:
        t2 = F(ev.get("tick2", ev["watch2"] + BEAT))
        on2 = t2 + math.ceil((F(ev.get("yourturn2", ev["watch2"] + 8.6)) - t2) / BEAT) * BEAT
        lock2 = F(ev["good2"]) if "good2" in ev else on2 + 8 * BEAT
        mus += [dict(stem="pulse_110_kick", start=on2, until=ZERO + 0.8, gain=[(on2, 0.2)]),
                dict(stem="pulse_110_full", start=on2, until=ZERO + 0.8, gain=[(on2, 0.0), (lock2, 0.26)])]
    mus.append(dict(stem="pulse_110_kick", start=V0, until=M0 + 0.5, gain=[(V0, 0.10)]))
    mus.append(dict(stem="pulse_110_full", start=M0, until=TOTAL, gain=[(M0, 0.16)]))
    sfx = [dict(f="heartbeat_fast", at=0.0, until=demo + 0.6, gain=[(0.0, 0.55), (HOLD, 0.35)], fade_out=2.0),
           dict(f="hit_low", at=HOLD - 0.15, gain=[(0, 0.5)]),
           dict(f="heartbeat_calm", at=F(ev["finale"]) + 1.0, until=F(ev.get("yourturn2", ev["finale"] + 18)), gain=[(0, 0.35)], fade_out=1.5),
           dict(f="resolve", at=ZERO, gain=[(0, 0.4)]),
           dict(f="heartbeat_calm", at=C0 - 0.5, until=TOTAL, gain=[(0, 0.3)], fade_out=1.2)]
    return dict(P=P, D=D, ducks=ducks, mus=mus, sfx=sfx, take_end=take_end, warnings=W, ev=ev)


def print_plan(p):
    ev = p["ev"]
    print(f"film {TOTAL:.1f} s ({int(TOTAL // 60)}:{TOTAL % 60:04.1f}) · timer 2:00 at F {T0} → 0:00 at F {ZERO} · events {'NOMINAL' if ev.get('_nominal') else 'measured'}")
    print(f"F 0.0–{HOLD} hook (black → held L0 frame) · F {HOLD}–{ZERO + FREEZE} take L 0–{p['take_end']:.2f} uncut · F {M0}–{C0} montage · F {C0}–{TOTAL} card")
    for k in sorted(p["P"], key=p["P"].get):
        print(f"  {k}  F {p['P'][k]:7.2f}–{p['P'][k] + p['D'][k]:7.2f}   (L {p['P'][k] - HOLD:7.2f})")
    for a, b, g in p["ducks"]: print(f"  duck Lens ×{g:.2f}  F {a:7.2f}–{b:7.2f}")
    for m in p["mus"]: print(f"  music {m['stem']:15s} F {m['start']:7.2f}–{m['until']:7.2f} gains {m['gain']}")
    for s in p["sfx"]: print(f"  sfx {s['f']:15s} F {s['at']:7.2f}")
    for w in p["warnings"]: print("  WARNING:", w)


def gain_expr(points, default=1.0):
    """Piecewise-constant gain over film time t with 0.25 s linear ramps between steps."""
    e = f"{points[0][1]}"
    for (t, g), (tp, gp) in zip(points[1:], points[:-1]):
        e = f"if(lt(t,{t - 0.25:.3f}),{e},if(lt(t,{t:.3f}),{gp}+({g}-{gp})*(t-{t - 0.25:.3f})/0.25,{g}))"
    return e


def duck_expr(ducks):
    terms = []
    for a, b, g in ducks:
        # smooth 0.15 s edges
        terms.append(f"(1-(1-{g})*clip(min((t-{a:.3f})/0.15,({b:.3f}-t)/0.15),0,1))")
    return "*".join(terms) if terms else "1"


def timer_seq(dst, kind):
    os.makedirs(dst, exist_ok=True)
    for k in range(int(TOTAL) + 2):
        v = 120 if k < T0 + 1 else max(0, 120 - (k - int(T0)))
        shutil.copyfile(os.path.join(OV, f"timer_{kind}", f"{v:03d}.png"), os.path.join(dst, f"{k:04d}.png"))


def render(take, outdir, ev, preview=False):
    p = plan(ev); print_plan(p)
    os.makedirs(outdir, exist_ok=True)
    work = os.path.join(outdir, "_work"); os.makedirs(work, exist_ok=True)
    timer_seq(os.path.join(work, "tbig"), "big"); timer_seq(os.path.join(work, "tcor"), "corner")
    Wd, Ht = (480, 270) if preview else (1920, 1080)
    sc = f"scale={Wd}:{Ht}"
    # crop.txt (w:h:x:y in raw pixels) cuts the Preview panel out of the window-only take first.
    cf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "crop.txt")
    pre = f"crop={open(cf).read().strip()}," if os.path.exists(cf) else ""
    OFF, P, D = ev["OFF"], p["P"], p["D"]
    M = os.path.join(OV, "montage")
    inputs = ["-i", take,                                                   # 0
              "-framerate", "1", "-i", os.path.join(work, "tbig", "%04d.png"),   # 1
              "-framerate", "1", "-i", os.path.join(work, "tcor", "%04d.png"),   # 2
              "-loop", "1", "-framerate", "30", "-t", "3.5", "-i", os.path.join(M, "m1_brief.png"),        # 3
              "-loop", "1", "-framerate", "30", "-t", "4.0", "-i", os.path.join(M, "m2_mcp_tall.png"),     # 4
              "-loop", "1", "-framerate", "30", "-t", "4.0", "-i", os.path.join(M, "m2_caption.png"),      # 5
              "-loop", "1", "-framerate", "30", "-t", "3.6", "-i", os.path.join(M, "m3_chest0.png"),       # 6
              "-loop", "1", "-framerate", "30", "-t", "3.6", "-i", os.path.join(M, "m3_chest1.png"),       # 7
              "-loop", "1", "-framerate", "30", "-t", "3.4", "-i", os.path.join(M, "m4_leaf.png"),         # 8
              "-loop", "1", "-framerate", "30", "-t", str(CARD), "-i", os.path.join(OV, "namecard.png"),  # 9
              "-loop", "1", "-framerate", "30", "-t", str(VIS), "-i", os.path.join(OV, "vision.png"),  # 10
              "-loop", "1", "-framerate", "30", "-t", "7.2", "-i", os.path.join(OV, "stills", "s1.jpg"),  # 11 bystander, wide (FLUX still)
              "-loop", "1", "-framerate", "30", "-t", "6.8", "-i", os.path.join(OV, "stills", "s2.jpg"),  # 12 bystander, close (FLUX still)
              "-loop", "1", "-framerate", "30", "-t", "6.8", "-i", os.path.join(OV, "stat.png"),  # 13 AHA readout
              "-loop", "1", "-framerate", "30", "-t", str(TAKE_LEN + VIS + 1), "-i", os.path.join(OV, "frame.png")]  # 14 instrument frame
    a0 = 15
    vo_keys = sorted(P, key=P.get)
    for k in vo_keys: inputs += ["-i", os.path.join(AUDIO, "vo", k + ".wav")]
    sfx_in = []
    for s in p["sfx"]: inputs += ["-i", os.path.join(AUDIO, "sfx", s["f"] + ".wav")]; sfx_in.append(s)
    for m in p["mus"]: inputs += ["-i", os.path.join(AUDIO, "music", m["stem"] + ".wav")]

    take_end = p["take_end"]; pad = TAKE_LEN - take_end
    fit = f"{pre}{sc}:force_original_aspect_ratio=increase,crop={Wd}:{Ht},setsar=1"
    g = []
    # video: held L0 frame (darkened, slow push-in), the take, montage, card
    g.append(f"[0:v]fps=30,{fit},format=yuv420p,split=3[vt1][vt2][vt3]")
    iw, ih, ix, iy = int(Wd * 0.9) // 2 * 2, int(Ht * 0.9) // 2 * 2, int(Wd * 0.05), int(Ht * 0.07)
    g.append(f"[14:v]{sc},format=yuv420p,split=2[fr1][fr2]")
    # vision: the ghost-hands demo (L watch1+1 .. +6) at 1/3.4 speed, darkened, mission line fades in
    vs = OFF + ev["watch1"] + 1.0
    g.append(f"[vt3]trim=start={vs:.3f}:duration={VIS / 3.4 + 0.2:.3f},setpts=3.4*(PTS-STARTPTS),fps=30,trim=duration={VIS},"
             f"eq=brightness=-0.06:saturation=0.85,scale={iw}:{ih},format=yuv420p[vvisi]")
    g.append(f"[fr2][vvisi]overlay={ix}:{iy}:shortest=1,trim=duration={VIS},format=yuv420p[vvis0]")
    g.append(f"[10:v]{sc},format=rgba,fade=t=in:st=2.0:d=1.2:alpha=1[visov]")
    g.append(f"[vvis0][visov]overlay=0:0:shortest=1,fade=t=in:st=0:d=0.6,fade=t=out:st={VIS - 0.6}:d=0.6,format=yuv420p[vvis]")
    # v3 hook: the person who freezes (two FLUX stills of one character), slow push-in, grain; AHA readout over the close-up
    g.append(f"[11:v]scale={Wd * 2}:-2,zoompan=z='1+0.00045*on':d=1:x='iw/2-(iw/zoom/2)':y='ih*0.45-(ih/zoom/2)':s={Wd}x{Ht}:fps=30,trim=duration=7.0,setsar=1,format=yuv420p[h1]")
    g.append(f"[12:v]scale={Wd * 2}:-2,zoompan=z='1.04+0.0005*on':d=1:x='iw*0.48-(iw/zoom/2)':y='ih*0.42-(ih/zoom/2)':s={Wd}x{Ht}:fps=30,trim=duration=6.6,setsar=1,format=yuv420p[h2a]")
    g.append(f"[13:v]{sc},format=rgba,fade=t=in:st=1.1:d=0.8:alpha=1[stov]")
    g.append(f"[h2a][stov]overlay=0:0:shortest=1,trim=duration=6.6,format=yuv420p[h2]")
    g.append(f"[h1][h2]xfade=transition=fade:duration=0.6:offset=6.4,noise=alls=9:allf=t,eq=saturation=0.9,fade=t=in:st=0:d=1.0,trim=duration={HOLD},format=yuv420p[vhold]")
    g.append(f"[vt1]trim=start={OFF:.3f}:end={OFF + take_end:.3f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={pad + 0.1:.3f},"
             f"trim=duration={TAKE_LEN},format=yuv420p[vtake0]")
    # v3.1: the Preview footage sits inset in a surface-style instrument frame (no edge-to-edge dark floor)
    g.append(f"[vtake0]scale={iw}:{ih}[vtk]")
    g.append(f"[fr1][vtk]overlay={ix}:{iy}:shortest=1,trim=duration={TAKE_LEN},format=yuv420p[vtake]")
    g.append(f"[vt2]trim=start={OFF + take_end - 0.05:.3f}:duration=0.04,setpts=PTS-STARTPTS,loop=loop={int(CARD * 30)}:size=1:start=0,setpts=N/30/TB,"
             f"boxblur=20:2,trim=duration={CARD}[vcardbg]")
    g.append(f"[9:v]{sc},format=rgba[ncard]")
    g.append(f"[vcardbg][ncard]overlay=0:0:shortest=1,fade=t=in:st=0:d=0.4,fade=t=out:st={CARD - 0.9}:d=0.9,format=yuv420p[vcard]")
    # montage
    g.append(f"[3:v]{sc},zoompan=z='1+0.0004*on':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={Wd}x{Ht}:fps=30,trim=duration=3.5,setsar=1,format=yuv420p[m1]")
    k = Wd / 1920
    g.append(f"color=c=0x0b1213:s={Wd}x{Ht}:r=30:d=4.0[m2bg]")
    g.append(f"[4:v]scale={Wd}:-2,format=rgba[m2t]")
    g.append(f"[m2bg][m2t]overlay=x=0:y='-{int(60 * k)}-t*{(260 * k):.1f}':shortest=1[m2s]")
    g.append(f"[5:v]{sc},format=rgba[m2c]")
    g.append(f"[m2s][m2c]overlay=0:0:shortest=1,trim=duration=4.0,setsar=1,format=yuv420p[m2]")
    g.append(f"[6:v]{sc}[m3a]")
    g.append(f"[7:v]{sc}[m3b]")
    g.append(f"[m3a][m3b]overlay=0:0:enable='lt(mod(t,{BEAT:.6f}),{BEAT * 0.38:.4f})':shortest=1,trim=duration=3.6,setsar=1,format=yuv420p[m3]")
    g.append(f"[8:v]{sc},zoompan=z='1+0.0003*on':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={Wd}x{Ht}:fps=30,trim=duration=3.4,setsar=1,format=yuv420p[m4]")
    g.append("[m1][m2][m3][m4]concat=n=4:v=1:a=0,fade=t=in:st=0:d=0.35[vmont]")
    g.append("[vhold][vtake][vvis][vmont][vcard]concat=n=5:v=1:a=0[vbase]")
    # timers: big over the hook and again at 0:00, corner pill over the take
    g.append(f"[1:v]{sc},format=rgba,fps=30,trim=duration={TOTAL},split=2[tbA][tbB]")
    g.append(f"[tbA]fade=t=in:st={T0 - 1.2}:d=0.6:alpha=1,fade=t=out:st=7.0:d=0.5:alpha=1[tbig1]")
    g.append(f"[tbB]fade=t=in:st={ZERO - 1.4}:d=0.5:alpha=1,fade=t=out:st={V0 - 0.45}:d=0.4:alpha=1[tbig2]")
    g.append(f"[2:v]{sc},format=rgba,fps=30,trim=duration={TOTAL},"
             f"fade=t=in:st={HOLD - 0.3}:d=0.5:alpha=1,fade=t=out:st={ZERO - 1.6}:d=0.5:alpha=1[tcor]")
    g.append(f"[vbase][tbig1]overlay=0:0:enable='lt(t,{HOLD + 0.2})'[v1]")
    g.append(f"[v1][tcor]overlay=0:0:enable='between(t,{HOLD - 0.3},{ZERO - 1.0})'[v2]")
    g.append(f"[v2][tbig2]overlay=0:0:enable='between(t,{ZERO - 1.4},{V0})',fade=t=out:st={TOTAL - 0.9}:d=0.9[vout]")

    # audio
    A = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"
    g.append(f"[0:a]{A},atrim=start={OFF:.3f}:end={OFF + take_end:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,"
             f"afade=t=out:st={take_end - 0.05:.3f}:d=0.05,apad=whole_dur={TAKE_LEN},adelay={int(HOLD * 1000)}:all=1,"
             f"volume='{duck_expr(p['ducks'])}':eval=frame,"
             f"afade=t=out:st={ZERO + 0.2}:d={FREEZE - 0.3}[lens]")
    vo_lbl = []
    for j, kk in enumerate(vo_keys):
        g.append(f"[{a0 + j}:a]{A},adelay={int(P[kk] * 1000)}:all=1[n{j}]"); vo_lbl.append(f"[n{j}]")
    g.append(f"{''.join(vo_lbl)}amix=inputs={len(vo_lbl)}:normalize=0:duration=longest,asplit=2[vo][vo2]")
    base = a0 + len(vo_keys); bed = []
    for j, s in enumerate(sfx_in):
        chain = f"[{base + j}:a]{A}"
        if "until" in s: chain += f",atrim=0:{s['until'] - s['at']:.3f},afade=t=out:st={max(0, s['until'] - s['at'] - s.get('fade_out', 0.5)):.3f}:d={s.get('fade_out', 0.5)}"
        chain += f",adelay={int(s['at'] * 1000)}:all=1,volume='{gain_expr(s['gain'])}':eval=frame[s{j}]"
        g.append(chain); bed.append(f"[s{j}]")
    base2 = base + len(sfx_in)
    for j, m in enumerate(p["mus"]):
        g.append(f"[{base2 + j}:a]{A},atrim=0:{m['until'] - m['start']:.3f},afade=t=in:d=0.6,afade=t=out:st={m['until'] - m['start'] - 1.0:.3f}:d=1.0,"
                 f"adelay={int(m['start'] * 1000)}:all=1,volume='{gain_expr(m['gain'])}':eval=frame[m{j}]")
        bed.append(f"[m{j}]")
    g.append(f"{''.join(bed)}amix=inputs={len(bed)}:normalize=0:duration=longest[bed]")
    g.append(f"[bed][vo2]sidechaincompress=threshold=0.02:ratio=6:attack=30:release=500[bedd]")
    g.append(f"[lens]asplit=2[lens1][lens2]")
    g.append(f"[lens1][vo][bedd]amix=inputs=3:normalize=0:duration=longest,atrim=0:{TOTAL},afade=t=out:st={TOTAL - 1.0}:d=1.0,"
             f"loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[aout]")
    # voice + Lens only copy (no music, no SFX), per the production skill
    g.append(f"[lens2]atrim=0:{TOTAL}[lensonly]")
    fg = ";\n".join(g)
    open(os.path.join(work, "graph.txt"), "w").write(fg)
    name = "final_preview.mp4" if preview else "final.mp4"
    venc = ["-c:v", "libx264", "-preset", "ultrafast" if preview else "slow", "-crf", "30" if preview else "18", "-pix_fmt", "yuv420p", "-r", "30"]
    sh(["ffmpeg", "-y", "-hide_banner", "-loglevel", "warning", *inputs, "-filter_complex", fg,
        "-map", "[vout]", "-map", "[aout]", *venc, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
        "-t", str(TOTAL), os.path.join(outdir, name),
        "-map", "[lensonly]", "-c:a", "pcm_s16le", "-t", str(TOTAL), os.path.join(work, "lens_stem.wav")])
    # voice-only film: same picture, Lens audio + narration, no music or heartbeat (input 0 = film, 1 = Lens stem, 2.. = VO)
    vm = [f"[{2 + j}:a]{A},adelay={int(P[kk] * 1000)}:all=1[n{j}]" for j, kk in enumerate(vo_keys)]
    vm.append(f"[1:a]{A}" + "".join(f"[n{j}]" for j in range(len(vo_keys))) +
              f"amix=inputs={len(vo_keys) + 1}:normalize=0:duration=first,afade=t=out:st={TOTAL - 1.0}:d=1.0,loudnorm=I=-16:TP=-1.5[a]")
    vm[-1] = vm[-1].replace(f"[1:a]{A}[n0]", f"[1:a]{A}[lz];[lz][n0]", 1)
    sh(["ffmpeg", "-y", "-hide_banner", "-loglevel", "warning", "-i", os.path.join(outdir, name), "-i", os.path.join(work, "lens_stem.wav"),
        *sum((["-i", os.path.join(AUDIO, "vo", kk + ".wav")] for kk in vo_keys), []),
        "-filter_complex", ";".join(vm), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL),
        os.path.join(outdir, name.replace(".mp4", "_voice_only.mp4"))])
    write_srt(p, os.path.join(outdir, name.replace(".mp4", ".srt")))
    # thumbnail: the hero frame (ghost hands pressing, about 3.5 s into the demo) + the Pulse title block
    th = OFF + ev["watch1"] + float(os.environ.get("THUMB_AFTER_DEMO", "3.5"))
    sh(["ffmpeg", "-y", "-hide_banner", "-loglevel", "warning", "-ss", f"{th:.3f}", "-i", take, "-i", os.path.join(OV, "thumb_text.png"),
        "-filter_complex", f"[0:v]{fit}[b];[1:v]{sc}[t];[b][t]overlay=0:0,split=2[a][c];[c]scale=1280:720[d]",
        "-map", "[a]", "-frames:v", "1", os.path.join(outdir, "thumbnail_1080.png"),
        "-map", "[d]", "-frames:v", "1", os.path.join(outdir, "thumbnail.png")])
    json.dump({k: v for k, v in p.items() if k != "D"}, open(os.path.join(outdir, name.replace(".mp4", "_plan.json")), "w"), indent=1, default=str)
    print("done:", os.path.join(outdir, name), f"{dur(os.path.join(outdir, name)):.2f} s")


def write_srt(p, path):
    vo = json.load(open(os.path.join(AUDIO, "vo", "lines.json")))["lines"]
    ts = lambda s: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(round((s % 1) * 1000)) % 1000:03d}"
    out = []
    for i, k in enumerate(sorted(p["P"], key=p["P"].get), 1):
        a = p["P"][k]; out.append(f"{i}\n{ts(a)} --> {ts(a + vo[k]['dur'])}\n{vo[k]['text']}\n")
    open(path, "w").write("\n".join(out)); print("wrote", path)


def selftest(workdir):
    """Fake take: grey video, the Lens clips placed at NOMINAL times + metronome ticks, OFF = 2.3 s. Then measure + preview render."""
    os.makedirs(workdir, exist_ok=True)
    OFF = 2.3; L_END = 116.0; n = int((OFF + L_END) * 48000)
    buf = np.zeros(n)
    rng = np.random.default_rng(1); buf += rng.normal(0, 0.003, n)          # room noise
    def put(clip, L, g=0.8):
        y = pcm(os.path.join(LENS, clip + ".wav"), 48000); i = int((OFF + L) * 48000); j = min(n, i + len(y)); buf[i:j] += g * y[: j - i]
    for k, clip, t, _ in EVENTS:
        if k != "triage2": put(clip, t)
    for (a, b) in ((10.0, 41.0), (84.0, 110.0)):
        t = a + BEAT
        while t < b: put("sfx_tick", t, 0.45); t += BEAT
    path = os.path.join(workdir, "fake_take.mov"); wav = os.path.join(workdir, "fake.wav")
    import wave
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(buf, -1, 1) * 32767).astype("<i2").tobytes())
    sh(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"testsrc2=s=640x366:r=30:d={OFF + L_END}", "-i", wav, "-c:v", "libx264", "-preset", "ultrafast",
        "-crf", "35", "-c:a", "aac", "-shortest", path])
    ev = measure(path, os.path.join(workdir, "events.json"))
    errs = {k: ev[k] - NOMINAL[k] for k in NOMINAL if k in ev}
    print("selftest: event error vs truth (s):", {k: round(v, 3) for k, v in errs.items()})
    render(path, workdir, load_events(os.path.join(workdir, "events.json")), preview=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = lambda n, d=None: a[a.index(n) + 1] if n in a else d
    if not a: sys.exit(__doc__)
    if a[0] == "measure": measure(a[1], opt("--out", "events.json"))
    elif a[0] == "plan": print_plan(plan(load_events(opt("--events"))))
    elif a[0] == "render": render(a[1], a[2], load_events(opt("--events")), preview="--preview" in a)
    elif a[0] == "selftest": selftest(a[1])
    else: sys.exit(__doc__)
