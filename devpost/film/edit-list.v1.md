# First Response: edit list (film v1, about 1:28)

**Source:** one continuous **window-only** capture of Lens Studio's Interactive Preview (about 1920×1100, 30 fps) with Lens audio, called `take.mov` below.

**Times:** *L* is Lens time, in seconds after Lens start. In the take, **source = L + OFF**, where OFF is the take's own lead-in. To measure OFF, find the first frame where the mat starts to grow, which is also the onset of the `sfx_arrive` chime.

**Estimated times:** every L time after 18.4 s depends on the operator following the pinch-and-click script below. Re-read each cut point from the take's frames and waveform before rendering, and keep the segment *events* the same even if the seconds move.

**Policy:**
- **No speed changes anywhere.** Every segment plays at 1.0×. Because nothing is sped up, no speed label is needed. If a speed change is ever added, it must carry a declared on-screen label and be listed in AUDIT.md.
- The film has three kinds of edit: an opening on black, two short **cuts** inside triage cases 2–3 (jump cuts on the same camera, which remove time and don't speed it up), and audio ducking.
- **No LEAF beat.** The story brief keeps the tech out of the story, so the LEAF run goes in the written description, not the film.

## 1. Take requirements: operator script for the continuous take

Set the camera kneeling at the manikin's right side, looking down at the chest. The ring, the readout, the instructor badge and the safety line on the mat must all be in frame. Lens audio on. Start the capture, then reset or start the Lens.

| L (approx.) | Do | Why |
|---|---|---|
| 0 → 21.0 | Hands off. Let arrival, title, greeting, ghost demo and "Your hands now" play. | Real-time choreography (demo at 9.6, handover at about 18.2–18.4) |
| 21.0 | **Pinch 1.** Then pinch on every ring pulse, one about every **0.55 s** (110/min), through **pinch 17**. | Locks gold at pinch 6 ("That's the rhythm"); arms guide at pinch 12 |
| ≈30.5 | From **pinch 18**, slow to one about every **0.75 s** (80/min). **Keep slow until you hear "A little faster"** (about pinch 23, L ≈34.3). | The Lens only speaks again 7 s after the arms line, so leaving the drift early loses `vo_faster` |
| after the voice | Pinch slightly quick, about every **0.52 s** (115/min), to **30**. Don't go faster than 0.5 s, or it reads "Slower". | Back in band by about the 3rd quick pinch; the ghost fades |
| ≈40.1 | Triage card appears. **Wait** for the narrator's slot (do nothing until L ≈45.5). | Room for VO 06 |
| 45.5 | Case 1: **Tap & shout** | Ring pulse, "Responds? NO" |
| 47.0 | **Check breathing** | Scan, then "Breathing normally? NO" at 49.0 |
| 50.5 | Choose **Recovery position** (wrong) | Card shakes; coral explanation in place; "Not quite…" |
| 55.0 | Choose **Call · start CPR** | "Right call"; case 2 loads at about 58.2 |
| 59.2 / 60.2 / 63.0 | Case 2: Tap & shout / Check breathing / **Call · recovery position** | Case 3 loads at about 66.2 |
| 67.2 / 68.2 / 71.0 | Case 3: Tap & shout / Check breathing / **Stay · reassure · ask** | Summary at about 74.2 |
| 85.0 | Pinch **Try again** | Ghost hands descend again |
| 92 | Stop capture | |

Expected summary for this script: triage **2 / 3 first try**. The rate numbers are whatever the run really produces.

## 2. Cut list

Film timecode is mm:ss.ss at 30 fps. Seg 2 maps film = L + 4.8, and seg 5 maps film = L − 2.2.

| Seg | Source in–out (L) | Film in–out | Len | On screen | VO line(s) | Lens audio | Supers |
|---|---|---|---|---|---|---|---|
| 1 | *(generated black)* | 0:00.00–0:04.80 | 4.80 | Black | 01 "I did a first-aid course once. Years ago." (0:00.70) | none; room tone `amb_room.wav` at −12 dB, fading in | none |
| 2 | **0.00–59.60** (continuous) | 0:04.80–1:04.40 | 59.60 | Arrival (0.5 s fade from black) → title → instructor badge and greeting → **HERO ghost demo, uncut** → "Your hands now" → pinches, gold lock, arms guide → drift: amber Faster, ghost back faintly → back to green, ghost fades → "30 compressions done" → triage card 1 → Tap & shout, Check breathing, wrong choice explained, retry, Right call → case 2 card loads | 02 (0:04.80), 03 (0:09.35), 04 (0:20.70), 05 (0:36.00), 06 (0:45.10) | Full, except: **ducked −14 dB** 0:09.40–0:14.35 (greeting) and 0:44.94–0:50.00 (triage intro); **−4 dB** under 04 and 05 (ticks and presses only) | **Honesty super** 0:05.50–0:13.50 |
| 3 | **62.60–65.20** | 1:04.40–1:07.00 | 2.60 | Case 2 ("Adult found slumped in a chair", checks done): pick **Call · recovery position**; green "Right call: breathing but no response → call, recovery position." | none | Full ("Right call.") | none |
| 4 | **66.30–67.70** | 1:07.00–1:08.40 | 1.40 | Case 3 card loads: "Casualty 3 of 3 · Adult sat down, feeling faint." | none | Full | none |
| 5 | **70.60–90.50** (continuous) | 1:08.40–1:28.30 | 19.90 | Case 3 pick **Stay · reassure · ask**, Right call → summary card (DRILL COMPLETE · TRAINING ONLY, real numbers), four gold bursts, ring turns gold → pinch **Try again** → ghost hands begin to descend → fade to black 1:27.30–1:28.30 | 07 (1:18.70), 08 (1:23.30) | Full for finale ("…call your local emergency number. Great work!"); −4 dB under 07; **−18 dB from 1:22.80** (replay voice) and fade out | **Title super** 1:23.80–1:28.30; **honesty super** 1:23.80–1:28.30 |

**Total: 88.30 s.**

**Cuts:**
- Joins 3/4 and 4/5 are straight cuts with 10 ms audio fades.
- The case title on the card changes at each join ("Casualty 2 of 3" → "3 of 3"), so the skip reads as moving on, not as a glitch.
- No dissolves.

**Ducking:** the in-Lens greeting and the triage intro are ducked so the narrator can be heard. Their captions stay fully readable on screen.

## 3. On-screen supers

All supers use the same font: a clean sans, for example Inter Medium from Google Fonts, or the Lens UI font if its licence allows. Text is white at 90% with a soft 40% black box. **Keep the Lens's own labels uncovered:** the safety line on the mat, TRAINING MANIKIN, the instructor badge and the SIMULATED STATES header.

| Super | Text | Film time | Position |
|---|---|---|---|
| Honesty | `Training simulation · not medical advice · call your local emergency number` | 0:05.50–0:13.50 and 1:23.80–1:28.30 | Bottom centre, 30 px, 48 px from the bottom. If it covers the mat's own safety line in the take, move it to the top edge instead. |
| Title | `First Response` / `a CPR rhythm drill for Spectacles` | 1:23.80–1:28.30 | Upper third, 72 px and 36 px, over the real frame (not a slide) |

There are **no other supers**: no "sped up" tag (nothing is), and no "AI" tag. The voice disclosures go in the upload description and AUDIT.md, as the story brief says.

## 4. Narration placement

Files are in `vo/`. Each WAV is trimmed, so its length is its slot.

| VO | File | Film start | Length |
|---|---|---|---|
| 01 | vo_01.wav | 0.70 | 3.66 |
| 02 | vo_02.wav | 4.80 | 4.40 |
| 03 | vo_03.wav | 9.35 | 4.85 |
| 04 | vo_04.wav | 20.70 | 2.34 |
| 05 | vo_05.wav | 36.00 | 3.08 |
| 06 | vo_06.wav | 45.10 | 4.80 |
| 07 | vo_07.wav | 78.70 | 3.28 |
| 08 | vo_08.wav | 83.30 | 3.02 |

**Fit check** (L times from `FirstResponse.ts` and the Lens clip lengths):
- **03** ends at L 9.40. The instructor's demo line starts at L 9.6.
- **04** sits after `vo_watch` ends (L 15.9) and before "Your hands now" (L 18.2–18.4).
- **05** ends at L 34.28. `vo_faster` cannot start before L 34.05 (7 s after the arms line) and starts at about L 34.3 with the script above. **This is the tightest fit.** If `vo_faster` lands earlier on the take, slide 05 up to 0.4 s earlier; it can overlap the silent tail of the arms clip.
- **06** sits over the ducked triage intro and ends before the operator's first triage click.
- **07** starts after `vo_finale` ends (L 80.66).
- **08** goes over the ducked replay.

## 5. Render plan: ffmpeg on Azure via `burst` (do not run on the Mac)

Bundle a `render/` folder containing:
- `take.mov`
- `vo/vo_01.wav`–`vo_08.wav`
- `amb_room.wav`, copied from `First Response/Assets/Audio/`
- `font.ttf`
- `super_honesty.txt`, `super_title1.txt`, `super_title2.txt` (use `textfile=` so the `·` and `→` need no escaping)
- `render.sh`, written from the sketch below

Then run:

```bash
COPYFILE_DISABLE=1 burst run -s d16 -t 30 -i render -o out -- 'bash $IN/render.sh'
```

The sketch for `render.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$IN"
OFF=0.00            # MEASURE: source seconds at Lens start (first mat-growth frame / sfx_arrive onset)
s(){ python3 -c "print(round($OFF+$1,3))"; }    # L -> source seconds
FONT="$IN/font.ttf"

# Segments: L in/out
S2A=$(s 0.00);  S2B=$(s 59.60)
S3A=$(s 62.60); S3B=$(s 65.20)
S4A=$(s 66.30); S4B=$(s 67.70)
S5A=$(s 70.60); S5B=$(s 90.50)

ffmpeg -y -i take.mov \
  -i vo/vo_01.wav -i vo/vo_02.wav -i vo/vo_03.wav -i vo/vo_04.wav \
  -i vo/vo_05.wav -i vo/vo_06.wav -i vo/vo_07.wav -i vo/vo_08.wav \
  -i amb_room.wav \
  -filter_complex "
  [0:v]fps=30,crop=1920:1080:0:10,setsar=1,format=yuv420p,split=4[s2][s3][s4][s5];
  [0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asplit=4[t2][t3][t4][t5];

  color=c=black:s=1920x1080:r=30:d=4.8,format=yuv420p,setsar=1[v1];
  anullsrc=r=48000:cl=stereo,atrim=duration=4.8,aformat=sample_fmts=fltp[a1];

  [s2]trim=${S2A}:${S2B},setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.5[v2];
  [t2]atrim=${S2A}:${S2B},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,afade=t=out:st=59.59:d=0.01[a2];
  [s3]trim=${S3A}:${S3B},setpts=PTS-STARTPTS[v3];
  [t3]atrim=${S3A}:${S3B},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=2.59:d=0.01[a3];
  [s4]trim=${S4A}:${S4B},setpts=PTS-STARTPTS[v4];
  [t4]atrim=${S4A}:${S4B},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=1.39:d=0.01[a4];
  [s5]trim=${S5A}:${S5B},setpts=PTS-STARTPTS[v5];
  [t5]atrim=${S5A}:${S5B},asetpts=PTS-STARTPTS,afade=t=in:d=0.01[a5];

  [v1][a1][v2][a2][v3][a3][v4][a4][v5][a5]concat=n=5:v=1:a=1[vc][lens];

  [lens]volume='if(between(t,9.40,14.35)+between(t,44.94,50.00),0.2,if(gte(t,82.80),0.126,if(between(t,20.70,23.04)+between(t,36.00,39.08)+between(t,78.70,81.98),0.63,1)))':eval=frame[lensd];

  [1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay=700:all=1[n1];
  [2:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay=4800:all=1[n2];
  [3:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay=9350:all=1[n3];
  [4:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay=20700:all=1[n4];
  [5:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay=36000:all=1[n5];
  [6:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay=45100:all=1[n6];
  [7:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay=78700:all=1[n7];
  [8:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay=83300:all=1[n8];
  [n1][n2][n3][n4][n5][n6][n7][n8]amix=inputs=8:normalize=0:duration=longest,volume=1.0,asplit=2[vo][voonly];

  [9:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:7,asetpts=PTS-STARTPTS,afade=t=in:d=0.8,afade=t=out:st=5.0:d=2.0,volume=0.25[room];

  [lensd][vo][room]amix=inputs=3:normalize=0:duration=first,afade=t=out:st=87.3:d=1.0,alimiter=limit=0.89[aout];

  [vc]drawtext=fontfile=${FONT}:textfile=super_honesty.txt:fontsize=30:fontcolor=white@0.9:box=1:boxcolor=black@0.4:boxborderw=12:x=(w-tw)/2:y=h-th-48:enable='between(t,5.5,13.5)+between(t,83.8,88.3)',
       drawtext=fontfile=${FONT}:textfile=super_title1.txt:fontsize=72:fontcolor=white@0.95:x=(w-tw)/2:y=h*0.16:enable='between(t,83.8,88.3)',
       drawtext=fontfile=${FONT}:textfile=super_title2.txt:fontsize=36:fontcolor=white@0.9:x=(w-tw)/2:y=h*0.16+92:enable='between(t,83.8,88.3)',
       fade=t=out:st=87.3:d=1.0[vout]
  " \
  -map "[vout]" -map "[aout]" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT/first-response_v1-story.mp4" \
  -map "[voonly]" -c:a pcm_s16le "$OUT/first-response_v1-voice-only.wav"
```

**Sketch notes:**
- **Crop:** `crop=1920:1080:0:10` takes 10 px off the top and bottom of the 1100-px window. Check that the safety line on the mat survives. If it doesn't, use `scale=-2:1080,pad=1920:1080:(ow-iw)/2:0` instead.
- **Duck windows:** they are in film time, and `volume` with `eval=frame` evaluates them on the concatenated program. If any cut point moves, recompute the windows.
- **Ramps:** the duck edges are hard switches. For smooth 150 ms ramps, use `sidechaincompress` keyed from `[vo]`, or replace the `volume` expression with a piecewise-linear one.
- **Extra outputs:** a voice-only copy is part of the skill's deliverables, so the sketch writes one. Also keep a Lens-only stem if Saurabh wants to remix.
- **Versioning:** keep every previous cut as `first-response_v<N>-<label>.mp4` before re-rendering.

## 6. Pickups (only if the main take fails)

| Pickup | When to use | How it joins |
|---|---|---|
| P1: drift re-run | `vo_faster` didn't fire, or the ghost return is hard to see | Replace seg 2's L 29.8–40.1 with the same span from run 2, cutting on a pinch at L ≈29.8 (count 17 on both). Declare "drift beat from a second run" in AUDIT.md. |
| P2: closer hero | Hand stacking doesn't read at phone size | Replace L 9.6–15.9 with the same span from a closer-camera run, cutting on the demo start. The narrator is silent there, and the Lens audio comes with the pickup. Declare it in AUDIT.md. |

## 7. QC before showing anyone

- Look at a frame every 2 s for foreign content (window-only capture).
- Check the safety line, TRAINING MANIKIN and the instructor badge are readable at 1080p.
- Run speech-to-text on the final mix: every narrator line must be intelligible over the Lens audio.
- Confirm no narrator line overlaps an unducked Lens line, especially VO 05 against `vo_faster`.
- Write `AUDIT.md`. It must list:
  - narrator: gpt-4o-mini-tts "ash" (synthetic);
  - instructor: gpt-4o-mini-tts "coral" (synthetic, scripted);
  - edits: black open, cuts in triage cases 2–3, ducking, any pickups;
  - no speed changes;
  - mouse clicks stand in for pinches;
  - the summary numbers are the real ones from this run.
