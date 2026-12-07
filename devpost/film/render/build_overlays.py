#!/usr/bin/env python3
"""Pre-build every picture the Pulse countdown film needs that does not depend on the raw take.
  python3 build_overlays.py <repo_root> <out_dir>
Needs Pillow + numpy. Writes (all 1920x1080 unless noted):
  timer_big/NNN.png, timer_corner/NNN.png   transparent, NNN = seconds left (120..000); 000 is yellow
  montage/m1_brief.png  m2_mcp_tall.png (tall)  m2_caption.png  m3_chest0.png  m3_chest1.png  m4_leaf.png   opaque "built with CLAD" stills
  namecard.png  vision.png  stat.png  thumb_text.png   transparent
Look: the Skills Atlas "surface" instrument craft. Dark teal ground #0b1213, thin graticule, one colour per
signal (channel), square-wave signal lines, instrument labels. Type: Instrument Sans + JetBrains Mono (OFL,
fonts/OFL-InstrumentSans.txt, fonts/OFL-JetBrainsMono.txt). The square wave runs at the CPR rate, 110/min.
Every montage picture is real project evidence: devpost/design-brief.md, evidence/mcp-calls.log,
tools/out/v2/*.png (Blender renders), evidence/leaf/runs-16-18.log; vision.png is the closing line. Re-run right before the render: the v2 renders may change."""
import os, sys, re, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "fonts")
SANS_P = os.path.join(FD, "InstrumentSans-var.ttf")
MONO_P = os.path.join(FD, "JetBrainsMono-var.ttf")
W, H = 1920, 1080

# surface palette (apps/surface/src/style.css)
BG = (11, 18, 19); BG2 = (14, 24, 25); PANEL = (17, 29, 30); LINE = (28, 42, 43); LINE2 = (43, 61, 62)
INK = (226, 236, 233, 255); DIM = (147, 168, 164, 255); FAINT = (98, 120, 117, 255)
CYAN = (82, 216, 232, 255); YELLOW = (242, 209, 58, 255); GREEN = (134, 226, 127, 255)
PINK = (242, 111, 195, 255); VIOLET = (169, 154, 255, 255); RED = (255, 91, 61, 255)
BPM = 110


def mono(size, wght=500):
    f = ImageFont.truetype(MONO_P, size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f


def sans(size, wght=500, wdth=100):
    f = ImageFont.truetype(SANS_P, size)
    try: f.set_variation_by_axes([wdth, wght])  # axes: Width, Weight
    except Exception: pass
    return f


def mk(d): os.makedirs(os.path.join(OUT, d), exist_ok=True); return os.path.join(OUT, d)


def mmss(s): return f"{s // 60}:{s % 60:02d}"


def a(c, alpha): return (c[0], c[1], c[2], alpha)


def shadow_text(img, xy, text, f, fill, anchor="mm", blur=10, alpha=170):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text(xy, text, font=f, fill=(0, 0, 0, alpha), anchor=anchor)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img, "RGBA").text(xy, text, font=f, fill=fill, anchor=anchor)


def tracked(d, xy, text, f, fill, spacing=4, anchor="ls"):
    x, y = xy
    tw = sum(d.textlength(c, font=f) + spacing for c in text) - spacing
    if anchor[0] == "m": x -= tw / 2
    elif anchor[0] == "r": x -= tw
    for c in text:
        d.text((x, y), c, font=f, fill=fill, anchor="l" + anchor[1]); x += d.textlength(c, font=f) + spacing
    return tw


def square_wave(d, x0, x1, y, amp, period, fill, width=3, phase=0.0, duty=0.35):
    """Square-wave signal from x0 to x1 around baseline y (high = y - amp). period in px, phase in cycles."""
    t0 = (phase % 1.0) * period
    xs = np.arange(int(x0), int(x1) + 1)   # sample per pixel, emit vertices at the edges
    ph = ((xs - x0 + t0) / period) % 1.0
    lv = np.where(ph < duty, y - amp, y)
    pts = [(xs[0], lv[0])]
    for i in range(1, len(xs)):
        if lv[i] != lv[i - 1]:
            pts.append((xs[i], lv[i - 1])); pts.append((xs[i], lv[i]))
    pts.append((xs[-1], lv[-1]))
    d.line(pts, fill=fill, width=width, joint="curve")


def glow_wave(img, x0, x1, y, amp, period, col, width=3, phase=0.0, glow=8):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    square_wave(ImageDraw.Draw(g), x0, x1, y, amp, period, a(col, 150), width + 4, phase)
    g = g.filter(ImageFilter.GaussianBlur(glow))
    if img.mode == "RGBA": img.alpha_composite(g)
    else: img.paste(g, (0, 0), g)
    square_wave(ImageDraw.Draw(img, "RGBA"), x0, x1, y, amp, period, col, width, phase)


def graticule(d, box, step=60, major=5, col=LINE, alpha=255, ticks=True):
    x0, y0, x1, y1 = box
    for i, x in enumerate(range(x0, x1 + 1, step)):
        d.line((x, y0, x, y1), fill=a(col, alpha if i % major else min(255, int(alpha * 1.6))), width=1)
    for j, y in enumerate(range(y0, y1 + 1, step)):
        d.line((x0, y, x1, y), fill=a(col, alpha if j % major else min(255, int(alpha * 1.6))), width=1)


def chan(d, x, y, ch, name, col, size=24, anchor="ls"):
    """Instrument channel label: colour swatch + 'CH1 · NAME'."""
    f = mono(size, 600)
    text = f"{ch} · {name}"
    tw = sum(d.textlength(c, font=f) + 3 for c in text) - 3 + size
    if anchor[0] == "r": x -= tw
    elif anchor[0] == "m": x -= tw / 2
    s = int(size * 0.5)
    d.rectangle((x, y - s - int(size * 0.18), x + s, y - int(size * 0.18)), fill=col)
    tracked(d, (x + size, y), text, f, col, spacing=3)


def frame(d, box, col=LINE2, fill=PANEL, tick=18, accent=None):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=fill, outline=col, width=1)
    c = accent or DIM
    for (px, py, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line((px, py, px + sx * tick, py), fill=c, width=2); d.line((px, py, px, py + sy * tick), fill=c, width=2)


# ---------------------------------------------------------------- timers (instrument readout)
big_d, corner_d = mk("timer_big"), mk("timer_corner")
fb, fl, fc = mono(220, 500), mono(24, 600), mono(52, 500)
SW, SH_ = 820, 120  # scope strip under the big digits
for s in range(120, -1, -1):
    col = YELLOW if s == 0 else INK
    sig = YELLOW if s == 0 else CYAN
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cy = H // 2 - 70
    shadow_text(im, (W // 2, cy), mmss(s), fb, col, blur=20, alpha=210)
    # scope strip
    sx0, sy0 = (W - SW) // 2, cy + 160
    box = (sx0, sy0, sx0 + SW, sy0 + SH_)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((box[0] - 10, box[1] - 10, box[2] + 10, box[3] + 10), fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle(box, fill=a(BG, 200), outline=a(LINE2, 255), width=1)
    for gx in range(box[0], box[2] + 1, 41):
        d.line((gx, box[1], gx, box[3]), fill=a(LINE2, 120), width=1)
    for gy in range(box[1], box[3] + 1, 30):
        d.line((box[0], gy, box[2], gy), fill=a(LINE2, 120), width=1)
    d.line((box[0], (box[1] + box[3]) // 2, box[2], (box[1] + box[3]) // 2), fill=a(LINE2, 230), width=1)
    period = SW / (BPM / 60 * 4.0)  # strip spans 4 s of 110/min rhythm
    glow_wave(im, box[0] + 6, box[2] - 6, box[3] - 28, 64, period, sig, 3, phase=(120 - s) * BPM / 60)
    d = ImageDraw.Draw(im, "RGBA")
    chan(d, box[0], box[3] + 44, "CH1", "COMPRESSIONS", sig, size=22)
    tracked(d, (box[2], box[3] + 44), f"{BPM} / MIN", fl, a(DIM, 255), spacing=3, anchor="rs")
    tracked(d, (box[0], box[1] - 16), "THE FIRST TWO MINUTES", mono(22, 500), a(DIM, 235), spacing=4)
    im.save(os.path.join(big_d, f"{s:03d}.png"))
    # corner readout, top right (same placement as before; clear of the Lens readout and badge)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA")
    x1, y1, x0, y0 = W - 48, 44 + 84, W - 48 - 250, 44
    d.rectangle((x0, y0, x1, y1), fill=a(BG, 190), outline=a(LINE2, 255), width=1)
    for (px, py, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line((px, py, px + sx * 10, py), fill=sig, width=2); d.line((px, py, px, py + sy * 10), fill=sig, width=2)
    square_wave(d, x0 + 20, x0 + 70, y0 + 58, 26, 25, sig, 3, phase=(120 - s) * 0.5)
    d.text((x0 + 22, y0 + 20), "CH1", font=mono(15, 600), fill=a(DIM, 255), anchor="ls")
    d.text((x1 - 22, y0 + 44), mmss(s), font=fc, fill=col, anchor="rm")
    im.save(os.path.join(corner_d, f"{s:03d}.png"))
print("timers ok")

# ---------------------------------------------------------------- montage (one design system)
md = mk("montage")
M_ = 120
CARD_BOX = (M_, 96, W - M_, H - 300)


def ground(w=W, h=H):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w * 0.7)) ** 2 + ((yy - min(h, H) * 0.45) / (max(h, H) * 0.9)) ** 2)
    k = np.clip(1.08 - 0.35 * r ** 1.5, 0.7, 1.08)
    base = np.array(BG, np.float32)
    arr = np.dstack([base[i] * k for i in range(3)])
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    graticule(ImageDraw.Draw(im, "RGBA"), (0, 0, w, h), step=40, major=5, col=LINE, alpha=110)
    return im


def title_block(img, ch, name, col, title, wave_y=H - 236):
    d = ImageDraw.Draw(img, "RGBA")
    # square-wave divider across the card, in the channel colour
    d.line((M_, wave_y, W - M_, wave_y), fill=a(LINE2, 255), width=1)
    glow_wave(img, M_, W - M_, wave_y, 22, (W - 2 * M_) / 14, col, 2, glow=6)
    d = ImageDraw.Draw(img, "RGBA")
    chan(d, M_, H - 166, ch, name, col, size=26)
    d.text((M_ - 4, H - 74), title, font=sans(76, 600), fill=INK, anchor="ls")


def header(d, box, left, right, col):
    x0, y0, x1, y1 = box
    tracked(d, (x0 + 48, y0 + 54), left, mono(22, 500), DIM, spacing=2)
    if right: tracked(d, (x1 - 48, y0 + 54), right, mono(22, 600), col, spacing=3, anchor="rs")
    d.line((x0 + 48, y0 + 78, x1 - 48, y0 + 78), fill=a(LINE2, 255), width=1)


def wrap(text, f, width, d):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) > width: out.append(line); line = w
        else: line = t
    return out + ([line] if line else [])


# m1: the design brief (real text from devpost/design-brief.md)
brief = open(os.path.join(ROOT, "devpost", "design-brief.md"), encoding="utf-8").read()
m = re.search(r"## The one spatial moment\n(.+?)\n\n", brief, re.S)
moment = re.sub(r"\*\*|\*", "", m.group(1).strip()) if m else ""
dc = [re.sub(r"\*\*|\*", "", x) for x in re.findall(r"^\d\. (.+)$", brief.split("## Done criteria")[1], re.M)][:7] if "## Done criteria" in brief else []
im = ground()
d = ImageDraw.Draw(im, "RGBA")
frame(d, CARD_BOX, accent=CYAN)
x0, y0, x1, y1 = CARD_BOX
header(d, CARD_BOX, "devpost/design-brief.md", "PLAN-LENS · DRAFT", CYAN)
colw = 820
d.text((x0 + 48, y0 + 150), "The one spatial moment", font=sans(42, 600), fill=INK, anchor="ls")
y, fm_ = y0 + 206, sans(30, 420)
for ln in wrap(moment, fm_, colw, d)[:9]:
    d.text((x0 + 48, y), ln, font=fm_, fill=a(DIM, 255), anchor="ls"); y += 44
cx = x0 + 48 + colw + 100
d.line((cx - 50, y0 + 118, cx - 50, y1 - 40), fill=a(LINE2, 255), width=1)
d.text((cx, y0 + 150), "Done criteria", font=sans(42, 600), fill=INK, anchor="ls")
y, fs_ = y0 + 208, mono(26, 400)
for i, c in enumerate(dc):
    t = c.split(":")[0]
    lines = wrap(t, fs_, x1 - 48 - cx - 70, d)[:2]
    d.text((cx, y), f"{i + 1:02d}", font=mono(26, 700), fill=CYAN, anchor="ls")
    for ln in lines:
        d.text((cx + 62, y), ln, font=fs_, fill=a(DIM, 255), anchor="ls"); y += 38
    y += 10
    if y > y1 - 40: break
title_block(im, "CH1", "BRIEF", CYAN, "It began as a plan.")
im.save(os.path.join(md, "m1_brief.png"))

# m2: the MCP call log, as a tall strip that film.py scrolls (real rows from evidence/mcp-calls.log)
rows = [r.rstrip("\n").split("\t") for r in open(os.path.join(ROOT, "evidence", "mcp-calls.log"), encoding="utf-8") if r.strip()]
fr = mono(28, 400); lh = 46
TH = 330 + lh * len(rows) + 400
tall = ground(W, TH)
d = ImageDraw.Draw(tall, "RGBA")
frame(d, (M_, 110, W - M_, TH - 120), accent=PINK)
header(d, (M_, 110, W - M_, TH - 120), f"evidence/mcp-calls.log  ·  {len(rows)} Lens Studio MCP calls", "CH2 · MCP", PINK)
y = 250
for i, r in enumerate(rows):
    ts, tool = r[0][11:], (r[1] if len(r) > 1 else "")
    dur, st = (r[3] if len(r) > 3 else ""), (r[4] if len(r) > 4 else "")
    if i % 2 == 0: d.rectangle((M_ + 24, y - lh // 2 + 2, W - M_ - 24, y + lh // 2 - 2), fill=a(BG2, 255))
    d.text((M_ + 48, y), ts, font=fr, fill=FAINT, anchor="lm")
    d.text((M_ + 270, y), tool, font=fr, fill=INK, anchor="lm")
    d.text((W - M_ - 330, y), dur, font=fr, fill=DIM, anchor="rm")
    c = GREEN if st == "ok" else RED
    d.rectangle((W - M_ - 250, y - 6, W - M_ - 238, y + 6), fill=c)
    d.text((W - M_ - 222, y), st or "?", font=fr, fill=c, anchor="lm")
    y += lh
tall.save(os.path.join(md, "m2_mcp_tall.png"))
cap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
g = np.zeros((H, W, 4), np.uint8); g[..., 0], g[..., 1], g[..., 2] = BG
ramp = np.clip((np.arange(H) - (H - 440)) / 240.0, 0, 1) ** 1.3
g[..., 3] = (ramp * 250).astype(np.uint8)[:, None]
cap.alpha_composite(Image.fromarray(g, "RGBA"))
title_block(cap, "CH2", "LENS STUDIO MCP", PINK, "CLAD built it, one call at a time.")
cap.save(os.path.join(md, "m2_caption.png"))

# m3: Blender builds (real renders from tools/out/v2), as two instrument viewports
v2 = os.path.join(ROOT, "tools", "out", "v2")


def viewport(img, box, path, label, sub, col, subcol):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img, "RGBA")
    frame(d, box, accent=col)
    inner = (x0 + 20, y0 + 20, x1 - 20, y1 - 84)
    iw, ih = inner[2] - inner[0], inner[3] - inner[1]
    yy, xx = np.mgrid[0:ih, 0:iw].astype(np.float32)
    r = np.sqrt(((xx - iw / 2) / iw) ** 2 + ((yy - ih * 0.45) / ih) ** 2)
    k = np.clip(1.15 - 0.9 * r, 0.55, 1.15)
    bg = np.dstack([np.full((ih, iw), c, np.float32) * k for c in (40, 58, 60)] + [np.full((ih, iw), 255, np.float32)])
    stage = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), "RGBA")
    p = Image.open(path).convert("RGBA")
    sc = max(iw / p.width, ih / p.height); p = p.resize((round(p.width * sc), round(p.height * sc)), Image.LANCZOS)
    stage.alpha_composite(p, ((iw - p.width) // 2, (ih - p.height) // 2))
    img.paste(stage.convert("RGB"), inner[:2])
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle(inner, outline=a(LINE2, 255), width=1)
    d.text((x0 + 24, y1 - 32), label, font=mono(28, 600), fill=INK, anchor="ls")
    d.text((x1 - 24, y1 - 32), sub, font=mono(28, 500), fill=subcol, anchor="rs")


for k in (0, 1):
    im = ground()
    half = (W - 2 * M_ - 56) // 2
    viewport(im, (M_, 96, M_ + half, H - 300), os.path.join(v2, "ghost_hands-top.png"), "ghost_hands.glb", "interlocked", VIOLET, DIM)
    viewport(im, (W - M_ - half, 96, W - M_, H - 300), os.path.join(v2, f"manikin-side-compress{k}.png"), "manikin.glb", f"Compress = {k}", VIOLET, YELLOW if k else DIM)
    title_block(im, "CH3", "BLENDER + MPFB", VIOLET, "Life-size hands. A chest that gives.")
    im.save(os.path.join(md, f"m3_chest{k}.png"))

# m4: LEAF pass (real lines from evidence/leaf/runs-16-18.log: the final build, first run block + run count)
LOGN = "runs-16-18.log"
log = open(os.path.join(ROOT, "evidence", "leaf", LOGN), encoding="utf-8").read().splitlines()
fin = [json.load(open(os.path.join(ROOT, "evidence", "leaf", f"run-{n}.json"))).get("status") for n in (16, 17, 18)]
npass, nfail = fin.count("succeeded"), len(fin) - fin.count("succeeded")
sel, prev = [], 0
for i, l in enumerate(log):                     # the first PASSED run whose whole C1..C7 sequence is in the log
    if "PASSED: first_response_drill" in l or "] C7 PASS" in l:   # a run block ends at the manager's PASSED line or at C7
        cs = [x.split("[FirstResponseScenario] ", 1)[1] for x in log[prev:i + 1] if "[FirstResponseScenario] C" in x and " PASS " in x]
        if len(cs) > len(sel): sel = cs
        if len(sel) >= 7: break
        prev = i + 1
im = ground()
d = ImageDraw.Draw(im, "RGBA")
frame(d, CARD_BOX, accent=GREEN)
x0, y0, x1, y1 = CARD_BOX
header(d, CARD_BOX, f"evidence/leaf/{LOGN}  ·  scenario first_response_drill", "CH4 · LEAF", GREEN)
fl_, fb_ = mono(27, 400), mono(27, 700)
y = y0 + 140
for c in sel:
    cid, rest = c[:2], c[2:].strip()
    rest = rest[4:].strip() if rest.startswith("PASS") else rest
    d.text((x0 + 48, y), cid, font=fb_, fill=DIM, anchor="ls")
    d.rectangle((x0 + 110, y - 22, x0 + 200, y + 6), fill=a(GREEN, 40))
    d.text((x0 + 155, y - 8), "PASS", font=fb_, fill=GREEN, anchor="mm")
    t = rest
    while d.textlength(t, font=fl_) > x1 - 48 - (x0 + 230) and len(t) > 10: t = t[:-2]
    if t != rest: t = t.rstrip(" ,·") + "…"
    d.text((x0 + 230, y), t, font=fl_, fill=INK, anchor="ls"); y += 48
y += 14
d.line((x0 + 48, y - 26, x1 - 48, y - 26), fill=a(LINE2, 255), width=1)
d.text((x0 + 48, y + 14), "PASSED: first_response_drill", font=mono(30, 700), fill=GREEN, anchor="ls")
if npass:
    d.text((x1 - 48, y + 14), f"runs 16–18 · {npass} / {npass + nfail} passed", font=sans(38, 600), fill=GREEN, anchor="rs")
title_block(im, "CH4", "LEAF", GREEN, "Tested start to finish, three times in a row.")
im.save(os.path.join(md, "m4_leaf.png"))
print("montage ok", npass, nfail)


# ---------------------------------------------------------------- name card, vision, stat, thumbnail
def radial(cx, cy, rx, ry, alpha, col=BG, power=0.8):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    al = np.clip(1.0 - r, 0, 1) ** power * alpha
    g = np.zeros((H, W, 4), np.uint8); g[..., 0], g[..., 1], g[..., 2] = col; g[..., 3] = al.astype(np.uint8)
    return Image.fromarray(g, "RGBA")


def grid_overlay(img, box, alpha=60, step=40):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    graticule(ImageDraw.Draw(g), box, step=step, major=5, col=LINE2, alpha=alpha)
    img.alpha_composite(g)


# namecard
im = Image.new("RGBA", (W, H), a(BG, 120))
im.alpha_composite(radial(W / 2, H / 2, W * 0.55, H * 0.62, 150))
d = ImageDraw.Draw(im, "RGBA")
chan(d, W // 2, H // 2 - 205, "CH1", "PULSE", CYAN, size=26, anchor="ms")
shadow_text(im, (W // 2, H // 2 + 10), "Pulse", sans(230, 600, 92), INK, anchor="ms", blur=24, alpha=170)
shadow_text(im, (W // 2, H // 2 + 104), "Your hands, guided.", sans(62, 500), CYAN, anchor="ms", blur=12)
glow_wave(im, W // 2 - 420, W // 2 + 420, H // 2 + 186, 26, 840 / 8, CYAN, 3, glow=7)
d = ImageDraw.Draw(im, "RGBA")
tracked(d, (W // 2, H // 2 + 262), "A CPR RHYTHM & TRIAGE DRILL FOR SPECTACLES · TRAINING SIMULATION", mono(24, 600), a(INK, 225), spacing=4, anchor="ms")
tracked(d, (W // 2, H - 96), "github.com/thExplorers42/pulse", mono(26, 400), DIM, spacing=2, anchor="ms")
im.save(os.path.join(OUT, "namecard.png"))

# vision line
im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
g = np.zeros((H, W, 4), np.uint8); g[..., 0], g[..., 1], g[..., 2] = BG
ramp = np.clip((np.arange(H) - (H - 600)) / 400.0, 0, 1) ** 1.4
g[..., 3] = (ramp * 225).astype(np.uint8)[:, None]
im.alpha_composite(Image.fromarray(g, "RGBA"))
glow_wave(im, W // 2 - 300, W // 2 + 300, H - 352, 20, 600 / 6, CYAN, 2, glow=6)
fv = sans(74, 560)
shadow_text(im, (W // 2, H - 250), "Expert hands for any bystander, anywhere,", fv, INK, anchor="ms", blur=14, alpha=170)
shadow_text(im, (W // 2, H - 160), "in the minutes that decide a life.", fv, CYAN, anchor="ms", blur=14, alpha=170)
d = ImageDraw.Draw(im, "RGBA")
tracked(d, (W // 2, H - 84), "TODAY, A DRILL ON A TRAINING MANIKIN. THAT IS WHERE IT STARTS.", mono(23, 600), YELLOW, spacing=4, anchor="ms")
im.save(os.path.join(OUT, "vision.png"))

# stat: opening readout over the frozen-bystander photo, lower-left third
im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
im.alpha_composite(radial(0, H, W * 0.9, H * 1.15, 245, power=0.95))
d = ImageDraw.Draw(im, "RGBA")
LX = 120
chan(d, LX, 512, "CH1", "CARDIAC ARREST", CYAN, size=22)
shadow_text(im, (LX - 6, 650), "350,000", mono(140, 600), INK, anchor="ls", blur=16, alpha=150)
d = ImageDraw.Draw(im, "RGBA")
tracked(d, (LX, 698), "OUT-OF-HOSPITAL CARDIAC ARRESTS A YEAR · US", mono(24, 500), DIM, spacing=3)
wl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
glow_wave(wl, LX, 1240, 772, 26, 1120 / 9, CYAN, 3, glow=7)
fade = np.clip(1.25 - (np.arange(W) - LX) / 1120.0, 0, 1)
al = np.asarray(wl).copy(); al[..., 3] = (al[..., 3] * fade[None, :]).astype(np.uint8)
im.alpha_composite(Image.fromarray(al, "RGBA"))
d = ImageDraw.Draw(im, "RGBA")
chan(d, LX, 846, "CH2", "BYSTANDER CPR", YELLOW, size=22)
shadow_text(im, (LX - 4, 958), "< 1 in 2", mono(110, 600), YELLOW, anchor="ls", blur=14, alpha=150)
d = ImageDraw.Draw(im, "RGBA")
tracked(d, (LX, 1002), "GET CPR FROM SOMEONE NEARBY", mono(24, 500), DIM, spacing=3)
tracked(d, (LX, 1044), "SOURCE: AMERICAN HEART ASSOCIATION", mono(17, 500), a(FAINT, 255), spacing=3)
im.save(os.path.join(OUT, "stat.png"))

# thumbnail title block
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA")
d.rectangle((0, 0, 900, H), fill=a(BG, 190))
grid_overlay(im, (0, 0, 900, H), alpha=70)
d = ImageDraw.Draw(im, "RGBA")
d.line((900, 0, 900, H), fill=a(LINE2, 255), width=1)
chan(d, 96, 170, "CH1", "PULSE", CYAN, size=26)
shadow_text(im, (88, 300), "Pulse", sans(200, 600, 92), INK, anchor="lm", blur=16)
shadow_text(im, (96, 440), "Your hands, guided.", sans(64, 560), CYAN, anchor="lm", blur=8)
glow_wave(im, 96, 800, 520, 24, 704 / 6, CYAN, 3, glow=6)
shadow_text(im, (96, 600), "the first two minutes,", sans(46, 460), INK, anchor="lm", blur=8)
shadow_text(im, (96, 660), "practised on a manikin", sans(46, 460), INK, anchor="lm", blur=8)
d = ImageDraw.Draw(im, "RGBA")
tracked(d, (96, 760), f"{BPM} / MIN · TRAINING SIMULATION", mono(24, 600), YELLOW, spacing=3)
im.save(os.path.join(OUT, "thumb_text.png"))
print("cards ok")
