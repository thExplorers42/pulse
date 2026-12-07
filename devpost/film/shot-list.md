# Shot list: First Response (about 150 s)

> **Superseded timings.** The film is now about 88 s, cut from one continuous take. The cut points, the pinch-and-click operator script and the narration slots are in [edit-list.md](edit-list.md), and that file wins wherever the two disagree. In particular, after the drift the ring goes back to green but can't re-lock gold before compression 30.

**Capture rule:** every shot comes from the **Lens Studio Preview window only**. Use window-only ScreenCaptureKit (`SCContentFilter(desktopIndependentWindow:)`) or Lens Studio's own preview capture. Never use `screencapture -v`/`-R`, region capture or full-screen capture. Check every frame for foreign content before keeping a file.

**Preview setup:**
- Spectacles Interactive Preview, simulated scene TODO(lead): Evening Outdoor or the scene you chose.
- Camera kneeling at the manikin's right side, looking down at the chest. The ring, the readout and the safety line on the mat must all be in frame.
- Same camera for every shot, so cuts don't jump. One wider "establishing" variant for shot 1.
- Lens audio on (ticks, presses, voice). Record the Lens audio with the picture.

**Lens timing reference** (from `FirstResponse.ts`, seconds after the Lens starts):

| Time | Event |
|---|---|
| 0 | Arrival |
| 1.4 | Title card |
| 4.6 | Instructor greeting |
| 9.2 | Ghost demo starts; hands land at about 10.2 and press 6 beats at 110 per minute |
| 17.8 | "Your hands now" |
| Compression 12 | Arms annotation |
| After 30 compressions | About 2 s pause, then triage |

**Pinch pace for in-band takes:** one click about every 0.55 s (110 per minute). For the drift take, one click about every 0.8 s (75 per minute) for 4–5 clicks, then back to 0.55 s.

| # | Film time | Shot (what to record) | Lens state / action | Audio | Keep visible |
|---|---|---|---|---|---|
| 1 | 0:00–0:08 | **Arrival, establishing.** Slightly wider kneel view; the mat and manikin grow in with the soft overshoot. | Lens start, 0–2 s | Room tone, `sfx_arrive`; VO line 1 | Safety line on the mat, TRAINING MANIKIN, AED "TRAINING DEVICE ONLY" |
| 2 | 0:08–0:17 | **Title, then the instructor appears.** The title card ("First Response · CPR rhythm & triage drill · Kneel beside the manikin"), then the badge with its pulsing pink speaking ring. | Lens 1.5–9 s. Trim the greeting so the VO sits under it, and duck the Lens voice to about −12 dB. | VO lines 2–3 | SIMULATED REMOTE INSTRUCTOR · scripted · synthetic voice |
| 3 | 0:17–0:32 | **HERO: the ghost hands.** Hands descend onto the lower half of the breastbone; the pink circle and arrow are drawn; six presses in time with the pulsing ring; the hands lift and fade; the readout reads **Your hands now**. **Uncut, no VO over the presses.** | Lens 9.2–18 s | Ticks, `sfx_ghost`, Lens `vo_watch` and `vo_yourturn`; VO line 4 only before the descent | Ring, hands, readout "Target 100–120 / min" |
| 4 | 0:32–0:52 | **Rhythm locks.** First pinches; the count climbs (2, 3 … 8), the rate settles to about 110, the status turns green "Good rhythm", the gauge needle sits in the band. At 5 in a row the ring turns **gold** with the lock chime and "Good rhythm · locked", the ghost is fully gone, and the Lens voice says "That's the rhythm. Hold it there." | Pinch at 0.55 s | Presses, `sfx_lock`, Lens `vo_good`; VO line 5 at the start | "Timing only · no depth measured" under the readout |
| 5 | 0:52–1:02 | **Arms annotation.** At compression 12, a pink "Keep arms straight / shoulders over hands" note with a vertical guide line is drawn beside the manikin. | Continue at 0.55 s through count 12–15 | Lens `vo_arms`, `sfx_draw` | The pink ink |
| 6 | 1:02–1:22 | **Drift and return (the adaptive ghost).** Slow down: the status turns amber **Faster**, the gold drops, the gauge needle slides left, the ghost hands **come back faintly** and pace the beat, and the Lens voice says "A little faster…". Speed back up: the band returns, gold re-locks, and the ghost fades again. | 4–5 pinches at 0.8 s, then 0.55 s up to 30 | `sfx_drift`, Lens `vo_faster`, `sfx_lock`; VO line 6 | The faint ghost, clearly visible |
| 7 | 1:22–1:27 | **Round done.** "30 compressions done" in gold. | Count 30 | `sfx_right` | |
| 8 | 1:27–1:58 | **Triage, case 1, end to end.** The card reads "TRIAGE DRILL · SIMULATED STATES · Casualty 1 of 3 · Adult collapsed on the floor." Click **Tap & shout**: a ring pulses at the shoulder, "Responds? NO". Click **Check breathing**: a scan over the chest, "Look, listen, feel…", then "Breathing normally? NO". Pick **Recovery position** (wrong): the card shakes and the coral explanation appears in place, "Not breathing normally: call, then start CPR." Pick **Call · start CPR**: green "Right call…". | Triage case 1 | `sfx_draw`, `sfx_wrong`, Lens `vo_wrong`, `sfx_right`, Lens `vo_right`; VO line 7 at the start | SIMULATED STATES header; "Training simulation · not medical advice" on the card |
| 9 | 1:58–2:06 | **Cases 2 and 3, quick.** Two short holds: each card's scene line and its green "Right call" confirmation (recovery position; stay · reassure). Cut, don't speed up. | Cases 2–3 | Lens `vo_right` ×2 | |
| 10 | 2:06–2:22 | **Summary and finale.** The card reads "DRILL COMPLETE · TRAINING ONLY", with "30 compressions", "Average N / min · P% in 100–120", the best streak and "Triage 2 / 3 first try". Four gold rings burst from the chest, the ring rotates gold, and the Lens voice says "Drill complete. In a real emergency, call your local emergency number. Great work." | Summary | `sfx_finale`, Lens `vo_finale`; VO line 8 after the Lens line | The real numbers from this run |
| 11 | 2:22–2:30 | **Try again.** Hover and pinch **Try again**; the ghost hands begin to descend again. Fade on the hands. End card text (caption over the real frame, not a separate slide): **First Response · a CPR rhythm drill for Spectacles**. | Try again | Tick fades out; VO line 9 | |

Total: about 150 s.

## Extra takes to capture (B-roll and safety)

- A clean take of the hero (shot 3) with the camera slightly closer to the chest, so the hand stacking reads on a phone screen.
- A second full run for the drift beat, in case the first run's drift doesn't trigger `vo_faster`. The Lens rate-limits voice lines to one every 7 s and only after compression 4.
- **Show me again** replay (optional insert in shot 6 if time allows).
- TODO(lead), optional 6 s: the LEAF `first_response_drill` run passing in the LEAF panel. It's a Lens Studio window capture too. Use it only if it fits the story beat "it checks every step".

## Hand-off

Production skill: `hackathon-demo-video` (narrated screen recording of the live product). Keep each previous cut as `first-response_v<N>-<label>.mp4`. Write `AUDIT.md` after the cut, listing the edits, the narrator voice source and the Lens TTS disclosure.
