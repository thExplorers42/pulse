# Story brief: First Response

**Project in one line** (checked against `First Response/Assets/Scripts/FirstResponse.ts`): a Spectacles Lens drill on a labeled virtual training manikin.
- Ghost hands demonstrate hand position and rhythm on the lower half of the breastbone, then fade.
- You pinch in rhythm. Only timing is read, and no depth is measured. You're coached toward 100–120 per minute by a metronome ring, a rate gauge, and a ghost that comes back only when you drift.
- A scripted, synthetic-voice "simulated remote instructor" draws marks on the manikin.
- A three-case triage drill uses simulated states.
- The drill ends with a summary and Try again.

## The six answers

1. **Whose moment?** Someone who took a first-aid course once, years ago, kneeling at a training manikin. They realize they don't remember how fast or exactly where, and they know that not knowing is what makes people freeze. Feeling: quiet unease ("would I just stand there?").
2. **Why do today's options fail them?** A video on a phone shows *someone else's* hands on *someone else's* manikin. You have to look away to watch it, and you can't hold a phone while your hands are on a chest. Hands-on courses are good, but most people take one once.
3. **The one reframing insight:** *Don't watch the instructor's hands. Put them on the manikin, in your view, and let them go when you've got it.* The repeatable line: **"The hands showed me once. Then they let go."**
4. **What makes it real?**
   - Real Lens Studio Interactive Preview footage of the whole drill.
   - The Lens's own sound carries the middle: the metronome tick, the press sounds, the gold lock chime, and the instructor's captioned synthetic voice.
   - Real numbers from that run on the summary card.
   - No external statistic. We chose not to cite one rather than risk an unverified medical number. The final narration ([voiceover.md](voiceover.md)) has none. TODO(lead): add one only if it's verified against its source and logged in AUDIT.md.
5. **The one strong example, start to finish:** one complete drill, from arrival and the ghost demo, through 30 compressions (locking in, drifting slow, the ghost returning and fading again) and one triage case with a wrong choice corrected in place, to the summary with that run's real numbers.
6. **How does the person end?** They stop guessing. The summary shows the rhythm was theirs, the instructor closes with "In a real emergency, call your local emergency number" (the product's own line), and they pinch **Try again**. Closing line: *"Next time, I'd know where my hands go."*

## Choices

- **Hook shape:** a lived moment in first person ("I did a course once. Years ago."). It's quiet, not dramatic. We don't stage an emergency, so there's no fake collapse and nothing that implies real-emergency use.
- **Register and music:** calm, warm and steady, like a good instructor's room. **No music bed.** The metronome tick *is* the soundtrack, and it sets the 110 per minute pace for the whole middle. Room tone (`amb_room.wav`) sits under the cold open.
- **Narrator voice:** an adult, unhurried, slightly self-conscious first-person voice. It must be clearly different from the instructor's "coral" voice so viewers never confuse the learner with the instructor. Preferred: Saurabh's own voice. Alternative: a different TTS voice. **Done for v1:** Azure gpt-4o-mini-tts voice **"ash"** (male, calm, conversational; clearly unlike the instructor's "coral"), in `vo/`. TODO(lead): keep it, or record your own voice to the same slot lengths (see [edit-list.md](edit-list.md) §4).
- **Narration share:** about 25%. The Lens carries the hero, the coaching and the triage beats with its own voice, ticks and captions. Narration fills only the gaps: the moment, the failure, the insight and the payoff.
- **Tech in the story?** No. CLAD, MCP and LEAF belong in the written description and the README. **LEAF beat: dropped.** In a film about the learner's moment it would read as a feature list, so the LEAF run goes in the written description and the README.
- **Nearest reference:** Aevy's short, for the first-person cold open and one reframing insight. The Quarter Turn film, for letting the Lens's silence and its own sounds carry the hero moment.
- **Real-world footage:** none. Every shot is **recorded from the Lens Studio Preview window only**, with window-only ScreenCaptureKit capture or Lens Studio's own preview capture, never region or full-screen recording. Check every frame for foreign content.
- **Length:** **about 88 s** (hard cap under 3:00). The film follows the Lens's real-time run once, with no padding and no speed changes. The old 150 s target came from padding. The cut is in [edit-list.md](edit-list.md).

## Framing (training simulation, no medical claims)

- The film calls it a *drill* and *practice* on a *training manikin*. It never says it teaches CPR, certifies anyone, or measures compression quality.
- The narration doesn't speak disclaimers (that's the skill rule). The Lens's own labels are part of the product and are in frame throughout: the safety line on the mat, TRAINING MANIKIN, SIMULATED REMOTE INSTRUCTOR · scripted · synthetic voice, SIMULATED STATES, and "Timing only · no depth measured". Keep those visible and readable in the shots; don't crop them out.
- The only "emergency" words in the film are the Lens's own closing line: call your local emergency number.

## Beats → shots

The full shot list is in [shot-list.md](shot-list.md), and the timed narration is in [voiceover.md](voiceover.md).

| # | Beat | Line | Picture | Sound |
|---|---|---|---|---|
| 1 | Moment | "I did a first-aid course once. Years ago." (over 4.8 s of black) | Arrival: mat and manikin grow in, with the safety line and TRAINING MANIKIN | Room tone, arrival chime |
| 2 | Failure | "How fast? Where do my hands go? … I'd guess." / "Videos show someone else's hands. Mine would be busy." | Title card at the manikin; the instructor badge appears | Instructor greeting (Lens), ducked |
| 3 | Insight + hero | *(narrator silent)*, then "They show me once." | **Ghost hands settle on the breastbone, press with the ring, fade: "Your hands now"** | Ticks, ghost whoosh, Lens voice |
| 4 | Proof: rhythm | Narration silent | Pinching, count climbing, "Good rhythm", the ring locking gold, the ghost gone | Press sounds, lock chime, Lens voice |
| 5 | Proof: drift | "When I drift, they come back." | "Faster" in amber, ghost returns faintly, instructor "A little faster", back to green "Good rhythm" and the ghost fades (gold can't re-lock before 30) | Lens voice |
| 6 | Annotation | none | Pink "Keep arms straight" ink drawn on the manikin | Lens voice |
| 7 | The hard part | "Then the part I'd actually freeze on." | Triage case 1: Tap & shout, Check breathing, wrong choice, explanation, right call | Lens SFX and voice |
| 8 | Payoff | Summary numbers | Summary card, gold burst, the instructor's closing line | Finale, Lens voice |
| 9 | Resolution | "Next time, I'd know where my hands go." | Try again; title over a real frame | Tick fades out |

## Disclosures (upload description and AUDIT.md, never in the film)

- **AI voice:** the in-Lens instructor is Azure OpenAI gpt-4o-mini-tts, voice "coral". The v1 narrator is also synthetic: Azure gpt-4o-mini-tts, voice "ash", a composite first-person persona. (Update this if Saurabh records his own voice.)
- **Music:** none.
- **Edits (planned, [edit-list.md](edit-list.md)):**
  - 4.8 s black opening;
  - one continuous take from Lens start to triage case 2;
  - two short cuts that skip the checks in triage cases 2 and 3;
  - the in-Lens greeting and triage intro ducked under the narrator;
  - an end super over the real frame;
  - **no speed changes**.

  If pickup P1 (drift beat from a second run) or P2 (closer hero) is used, say so. TODO(lead): confirm against the actual cut.
- **Mouse input:** pinches are mouse clicks in Interactive Preview. The pinch stands in for compression timing only. There's no depth.
- **Staged scenes:** none. The first-person narrator is a composite persona, not a real incident.
- **Sample data:** casualty states are simulated by design. Summary numbers come from the recorded run.

## Stranger test (fill after the cut)

- Problem felt within about 10 s? TODO(lead)
- One repeatable line? "The hands showed me once. Then they let go." TODO(lead): confirm it lands.
- One example seen through to the payoff? TODO(lead)
- Twist still a surprise? There's no twist. The reveal is the hero moment, and it must not be shown or described in the title card or opening line.
- Not yet listened to by a human: everything. The narrator WAVs have only been checked by speech-to-text, and all eight transcripts match the script. TODO(lead)
