# Pulse: edit list (countdown cut v2, 2:21)

Previous edit (88 s, cut triage): [edit-list.v1.md](edit-list.v1.md). Story: [story-brief.md](story-brief.md). Lines: [voiceover.md](voiceover.md).

## 0. Operator script for the take (read this before recording)

**What it is:** one continuous **window-only** capture of Lens Studio Interactive Preview, about 1920×1100 at 30 fps, **with the Lens audio**. Save it to `evidence/recording/raw.mov` (or `raw.mp4`). Take the `record` slot first. Allow about 2:00 of recording.

**Why the audio matters:** the render finds every cut point by matching the Lens's own sound clips in the take: `sfx_arrive`, `vo_watch`, `vo_yourturn`, `vo_good`, `vo_arms`, `vo_faster`, `vo_triage`, `vo_finale` and the metronome tick. So the Lens audio must be in the file. If it can't be captured, write the times by hand in `devpost/film/render/events.override.json` (§4).

**Set-up:**
- Camera kneeling at the manikin's right side, looking down at the chest. The ring, the readout, the instructor badge and the mat's safety line must all be in frame.
- Preview scene: Evening Outdoor.
- Hide the cursor in the capture if the recorder allows it. Otherwise park it away from the chest between clicks.
- No LEAF banner and no log overlay on the Preview.

**Timings:** times are seconds after Lens start (*L*). Pinch = click the chest. Pace: **110/min = one click on every ring tick, about every 0.55 s.**

| L (about) | Do | What happens / why |
|---|---|---|
| −2 → 0 | Start the capture. Wait 2 s, then start or reset the Lens. | The first frame of the stage growing is the empty plaza. The film holds that frame for 10 s under the hook. |
| 0 → 23 | **Hands off.** Don't click; a click skips the choreography. | Arrival, title, greeting, **ghost demo** (about 10–16.5), "Your hands now" (about 18.6, line ends about 22.8) |
| 23.0 | **Round 1, pinch 1**, then one per tick through **pinch 17** (about L 31.7) | Gold lock at pinch 6 ("That's the rhythm"). Arms ink and line at pinch 12. |
| ≈32.5 | From **pinch 18**, slow to **one per 0.8 s (75/min)**. **Stay slow until you hear "A little faster"** (about pinch 22–23, L 36–37). | Amber "Faster" and the ghost returns: that's the drift beat. The Lens only speaks 7 s after its previous line, so speeding up early loses the line. |
| after the line | **One per 0.52 s (115/min) up to 30.** Never faster than 0.5 s, or it reads "Slower". | Back in band at about the 3rd quick pinch. Gold re-locks after 3 in-band pinches. "30 compressions done" at about L 40.5. |
| ≈45 | **Triage case 1:** Tap & shout · Check breathing (wait 2 s for the result) · **Recovery position (wrong)** · wait for "Not quite…" (4 s) · **Call · start CPR** | A wrong choice explained in place, then the right call |
| ≈58 | **Case 2:** Tap & shout · Check breathing · **Call · recovery position** | |
| ≈65 | **Case 3:** Tap & shout · Check breathing · **Stay · reassure · ask** | Summary at about L 72: gold burst, then "Drill complete… call your local emergency number" (6.5 s) |
| ≈72 → 84 | **Hands off on the summary** for about 5.5 s after the instructor's line ends | The narrator's c07 sits here |
| ≈84 | Pinch **Try again** | The ghost hands demonstrate once more (about 6 s), then "Your hands now" (about L 92.6) |
| ≈94.5 | **Round 2:** start about 2 s after "Your hands now" *begins* (the line keeps playing). Then do **exactly 30 pinches, steady 110/min, no drift.** | Gold at 6, arms ink at 12, "30 compressions done" at about L 110.3. That lands just before the 0:00 moment at L 111. |
| ≈111 → 116 | Hands off for 4–5 s, then **stop the capture** | The render ends the take before the next triage card appears |

If something goes wrong (a missed drift line, a mis-click), redo the whole take; the film uses it uncut. Fallback pickups are in §5.

**Hand-off checklist after the take:**
- Scrub the file for foreign windows and notifications. It must be window-only.
- Check the Lens audio is audible.
- Save the file as `evidence/recording/raw.mov`.
- Release the `record` slot.
- Run `bash devpost/film/render/render_on_azure.sh` (§3).

## 1. Film structure (film time F)

The take plays **once, uncut, at 1×**, from Lens start (L 0) to L 112.5. **F = L + 10.0** throughout. There are no cuts inside the Lens footage and no speed changes.

| F | Source | On screen | Overlay | Sound |
|---|---|---|---|---|
| 0.0–10.0 | **Held frame** of the take at L 0.05 (empty plaza), dimmed, slow 1.00→1.06 push-in, fading in from black 0.5–1.7 | The place where it will happen | **Big timer** "2:00 / THE FIRST TWO MINUTES" fades in at 0.4 and starts counting at **F 1.0** | `heartbeat_fast` (118/min); c01 at 0.6, c02 at 4.9; `hit_low` at 9.85 |
| 10.0–≈20 | Take L 0 → (vo_watch #1) | Stage grows in, title card "First Response", instructor badge and greeting | Big timer fades out, the **corner pill** (top right, coral dot) fades in at 9.7 | Lens audio on; greeting ducked ×0.12 under c03 and c04; heartbeat continues |
| ≈20–28.7 | Take, ghost demo | **HERO:** ink circle and arrow; ghost hands press with the ring at 110; chest dips; hands lift and fade | Corner timer | Heartbeat fades out into the Lens metronome; Lens "Heel of one hand…"; c05 after it (Lens ×0.63 under c05) |
| ≈28.7–≈51 | Take, round 1 | "Your hands now", pinches, gold lock, arms ink, **drift: Faster, ghost returns**, "A little faster", re-lock, "30 compressions done" | Corner timer | Pulse kick enters on the first tick at or after "Your hands now"; the full pulse from the lock (vo_good); c06 in the gap before "A little faster" |
| ≈51–≈84 | Take, triage and summary | Three cases, one wrong and explained; summary with real numbers and gold burst | Corner timer | Lens carries it; pulse thins to kick ×0.13; the bed stops at the summary |
| ≈84–≈111 | Take, Try again and round 2 | Summary held (c07); Try again; ghost demo replay (c08; Lens ×0.12); round 2 to "30 compressions done" | Corner timer | Slow `heartbeat_calm` from the summary until round 2; the pulse returns on the new metronome phase; c09 at 118.4 |
| 119.6–122.5 | Take L 109.6–112.5 | "30 compressions done" | **Big timer** returns to centre; **0:00 in gold** at F 121.0 | `resolve` chord at 121.0; Lens audio fades 121.2–122.4 |
| 122.5–137.0 | **Built-with-CLAD montage** (14.5 s) | m1 `design-brief.md` 3.5 s → m2 MCP call log scrolling 4.0 s → m3 Blender hands plus the manikin flipping Compress 0/1 on the 110 beat 3.6 s → m4 LEAF PASS lines 3.4 s | Each card carries its own caption | c10, c11, c12; quiet pulse ×0.16 |
| 137.0–141.0 | Name card over the take's last frame, blurred | **Pulse / Your hands, guided. / a CPR rhythm and triage drill for Spectacles / github.com/thExplorers42/pulse** | | c13 at 137.5; `heartbeat_calm`; fade to black 140.1–141.0 |

**Total: 141.0 s (2:21).** The timer reads 2:00 at F 0.4–2.0 and 0:00 at F 121.0. That's exactly 120 film seconds.

**Safety-line rule:** nothing covers the Lens's own labels: the mat safety line, TRAINING MANIKIN, the instructor badge, "Timing only · no depth measured" and SIMULATED STATES. The corner pill sits top right, above the readout. Check it on the real take (§6).

**Edge cases (handled by `film.py`):**
- If the second triage would start before L 112.5, the take is cut 0.15 s before it and the last frame is held.
- If "A little faster" never fired, c06 sits after the arms line, and the plan prints a warning.
- Every overlap prints `WARNING:` in the plan. Read it in the job log.

## 2. Pre-built assets (done, no footage needed)

| Path | What |
|---|---|
| `audio/vo/c01–c13.wav`, `lines.json`, `narration.json`, `take.mp3` | ElevenLabs Brian narration: one take, split |
| `audio/music/pulse_110_full.wav`, `pulse_110_kick.wav` | 140 s, 110 bpm exactly, beat 1 at t = 0. Kick, off-beat hat, 16th shaker, a quiet 55 Hz sub breathing per bar. Synthesised (`render/make_audio.py`). |
| `audio/sfx/heartbeat_fast.wav` (118/min, 30 s), `heartbeat_calm.wav` (62/min, 24 s), `hit_low.wav`, `resolve.wav` | Synthesised, with harmonics so phone speakers carry the heartbeat |
| `render/overlays/timer_big/000–120.png`, `timer_corner/000–120.png` | Timer frames (IBM Plex Mono, OFL); 000 is gold |
| `render/overlays/montage/*.png` | m1 brief, m2 MCP log strip plus caption, m3 Blender (Compress 0/1), m4 LEAF. All rebuilt from the real files at render time. |
| `render/overlays/namecard.png`, `thumb_text.png` | Name card; thumbnail title block |
| `render/film.py` | measure → plan → render (ffmpeg); also writes the voice-only film, the SRT, the plan and the thumbnail |
| `render/render_on_azure.sh` | Rebuilds overlays, stages the bundle, runs `burst`, copies the results to `devpost/video/` |

**Tested:** `film.py selftest` built a fake take (test pattern plus the Lens clips at nominal times, Lens start at 2.3 s). It found every event to the millisecond, and rendered a 480×270 preview end to end (141.00 s, −16.3 LUFS). The STT of that mix reads the narration and Lens lines in the right order. **Not tested:** the full 1080p render on Azure's ffmpeg (Ubuntu 24.04, ffmpeg 6.1), which wasn't run per instructions, and detection on a real capture.

## 3. Render (run once `evidence/recording/raw.mov` exists)

```bash
cd /Users/saurabh/.t3/worktrees/ar-with-specs/specs-first-response-70714d28810cd4e5
bash devpost/film/render/render_on_azure.sh            # full 1080p -> devpost/video/final.mp4 (+ voice-only, SRT, thumbnail)
PREVIEW=1 bash devpost/film/render/render_on_azure.sh  # optional: 480x270 fast check first
```

The `burst` line inside the script, for reference:

```bash
COPYFILE_DISABLE=1 burst run -s d16 -t 45 -i devpost/film/render/_bundle -i evidence/recording/raw.mov -o devpost/film/render/_out -- \
  'cd $IN/_bundle/film/render && uv run -q --with numpy python film.py measure $IN/raw.mov --out $OUT/events.json \
   && uv run -q --with numpy python film.py render $IN/raw.mov $OUT --events $OUT/events.json && rm -rf $OUT/_work'
```

Expect about 2.5 min of VM start-up plus 2–3 min of work, and a few rupees. If it prints SPEND LOCK, stop and tell Saurabh.

**Outputs, copied to `devpost/video/`:**
- `final.mp4` (1080p30, x264 CRF 18, AAC 192k, −16 LUFS)
- `final_voice_only.mp4` (Lens audio plus narration, no music or heartbeat)
- `final.srt` (narration captions)
- `thumbnail.png` (1280×720) and `thumbnail_1080.png`

`render/events.json` keeps the measured events. An earlier `final.mp4` is kept as `final_prev_HHMM.mp4`.

## 4. If detection misses an event

`film.py measure` prints every event with a match score, and anything below 0.45 is "MISSING". Put the corrections in `devpost/film/render/events.override.json`. Use Lens seconds, except `OFF`, which is the take second at which the stage starts growing. Then re-run the script; the override is bundled automatically. Example:

```json
{"OFF": 2.10, "watch1": 10.05, "yourturn1": 18.65, "arms": 29.4, "faster": 36.9, "finale": 72.8, "watch2": 84.2}
```

To check placements locally without rendering, run `~/.cache/hackathon-demo-video/venv/bin/python devpost/film/render/film.py plan --events devpost/film/render/events.json`.

## 5. Pickups (only if a re-take is impossible)

| Problem | Fix | Disclose |
|---|---|---|
| "A little faster" didn't fire | Keep the take. The ghost return still shows the drift, and c06 carries the beat. | none |
| Round 2 too short (fewer than 30 pinches before you stopped) | Keep it. The last frame holds under 0:00. | none |
| Lens audio missing | Write `events.override.json` by hand from the frames, and rely on the metronome-phase estimate (watch1 + 0.545 s). | none |
| Foreign window or notification in frame | **Re-take.** Don't patch. | n/a |

## 6. QC before showing anyone

1. `ffprobe` duration is 141.0 s, and the timer reads 0:00 exactly when "30 compressions done" (or the held frame) shows.
2. Frames every 5 s at full size: corner pill clear of the Lens labels; nothing foreign; the held hook frame really is the empty plaza.
3. STT of `final.mp4`: all 13 narrator lines are intelligible, and no narrator line sits on an unducked Lens line.
4. Pulse on the beat: in `final_voice_only` against `final`, the kick should land on the Lens ticks. If it flams, set `"tick1"` in the override.
5. Write `devpost/film/AUDIT.md` from the disclosures in `devpost/video/upload.md`, with the real event times and summary numbers.
