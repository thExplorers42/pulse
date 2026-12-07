# First Response voiceover (final, about 88 s film)

**Narrator:** first person, calm and warm, a little self-conscious: an ordinary adult remembering, not an announcer. Generated with Azure AI Foundry **gpt-4o-mini-tts**, voice **"ash"**. That's a male voice, which keeps it clearly different from the in-Lens instructor's brighter female voice, **"coral"**, so the learner and the instructor never blur. Files: [vo/](vo/) (`vo_01.wav` … `vo_08.wav`). Text, voice, model and durations are in [vo/vo_lines.json](vo/vo_lines.json). Every line was checked by speech-to-text (`gpt-4o-transcribe-diarize`), and the transcripts match the script. **No human has listened to them yet.** If Saurabh records his own voice instead, keep each line within its slot length below.

**Rules this script keeps:**
- No medical claims, no statistics, and no "AI".
- The narrator never names the instructor. The Lens's own badge ("SIMULATED REMOTE INSTRUCTOR · scripted · synthetic voice") does that on screen.
- No spoken disclaimers.
- The only emergency wording in the film is the Lens's own closing line.

**Timing:**
- Film time comes from [edit-list.md](edit-list.md). *L* is Lens time, in seconds after Lens start, in the single continuous take.
- Slot length is the WAV duration. Each file is trimmed, so its length equals the time it occupies.
- *Lens:* marks the Lens's own voice, which carries those stretches. Its exact words are taken from the clips by speech-to-text.

| # | Film in–out | L (take) | Line (narrator) | Slot | Under it | Lens audio |
|---|---|---|---|---|---|---|
| 01 | 0:00.70–0:04.36 | before L 0 | "I did a first-aid course once. Years ago." | 3.66 s | Black and room tone; the mat starts to grow in on "years ago" (0:04.8) | none yet |
| 02 | 0:04.80–0:09.20 | 0.0–4.4 | "How fast? Where do my hands go? … I'd guess." | 4.40 s | The mat and manikin grow in; title card "First Response · CPR rhythm & triage drill" | Arrival chime, full |
| 03 | 0:09.35–0:14.20 | 4.55–9.40 | "Videos show someone else's hands. Mine would be busy." | 4.85 s | The instructor badge appears; caption "Hi, I'm your simulated instructor. Let's practise." | Greeting **ducked −14 dB** |
| | 0:14.40–0:20.70 | 9.6–15.9 | *(narrator silent: HERO)* | | Pink circle and arrow; ghost hands descend, press six times with the ring at 110/min, lift and fade | *Lens:* "Watch the hands: heel of one hand on the lower half of the breastbone, the other hand on top." Ticks, full |
| 04 | 0:20.70–0:23.04 | 15.9–18.24 | "They show me once." | 2.34 s | Hands gone; ring still pulsing; ink fading | Ticks −4 dB |
| | 0:23.0–0:36.0 | 18.2–31.2 | *(silent)* | | "Your hands now"; pinches; count climbs; ring locks **gold**; dashed "Keep arms straight, shoulders over hands" guide at 12 | *Lens:* "Your hands now: pinch the chest in time with the ring." · lock chime · "That's the rhythm. Hold it there!" · "Keep your arms straight, shoulders over your hands." |
| 05 | 0:36.00–0:39.08 | 31.2–34.28 | "When I drift, they come back." | 3.08 s | Amber **Faster**; gold drops; the ghost hands return faintly and pace | Presses, drift tone, −4 dB |
| | 0:39.1–0:44.9 | 34.3–40.1 | *(silent)* | | Back in band, green **Good rhythm**; the ghost fades again; "30 compressions done" | *Lens:* "A little faster. Aim for one hundred to one hundred twenty a minute." Full |
| 06 | 0:45.10–0:49.90 | 40.3–45.1 | "Then the part I'd actually freeze on. What do I do first?" | 4.80 s | Card "TRIAGE DRILL · SIMULATED STATES · Casualty 1 of 3 · Adult collapsed on the floor." | Triage intro **ducked −14 dB** |
| | 0:50.0–1:12.0 | 45.1–59.6, then cuts | *(silent)* | | Tap & shout → "Responds? NO"; Check breathing → "NO"; wrong choice (Recovery position) explained in place; retry → "Right call"; cases 2 and 3 in short cuts | *Lens:* wrong buzz · "Not quite. Read the card, and try again." · "Right call." ×3 |
| | 1:12.0–1:18.5 | 74.2–80.7 | *(silent)* | | Summary: DRILL COMPLETE · TRAINING ONLY, this run's real numbers; four gold bursts | *Lens:* "Drill complete. In a real emergency, call your local emergency number. Great work!" Full |
| 07 | 1:18.70–1:21.98 | 80.9–84.18 | "The hands showed me once. Then they let go." | 3.28 s | The gold ring turns over the summary card | −4 dB |
| 08 | 1:23.30–1:26.32 | 85.5–88.52 | "Next time, I'd know where my hands go." | 3.02 s | Pinch **Try again**; the ghost hands begin to descend again; end super | Replay voice **ducked −18 dB**, fading |
| | 1:27.3–1:28.3 | 89.5–90.5 | *(end)* | | Fade to black | Fade |

**Total narration:** 29.43 s of audio over an 88.3 s film, about 33%. That's more than the brief's 25%, because the Lens's voice already fills the middle; no narrator line sits on top of a Lens line except the two ducked intros.

**What changed from the draft:**
- Cut "Courses are good. I just took one once." and "…and then let go." They collided with Lens lines, and the payoff line (07) now carries "let go" alone.
- The film is ~88 s, not 150 s, because it now follows the Lens's real-time run with no padding and no speed changes.
- Line 04 ("They show me once.") plants the payoff line 07.

**Truth check against `FirstResponse.ts`:**
- The ghost demo runs before the handover.
- In pace mode the ghost returns at opacity 0.55 when the rate leaves 100–120 (after compression 3) and drops to 0 once you're back in band after the first lock.
- The wrong triage choice shows the case's explanation in place and lets you retry.
- The summary numbers are computed from the run.
- The narration claims nothing about depth, certification, outcomes or real emergencies.
- Note: after a drift, the ring does **not** re-lock gold before compression 30 (it needs 5 in-band presses in a row, and coming back into band takes about 3 presses). So the film shows "back to green, ghost fades", not "gold again".
