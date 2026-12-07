# Story brief: Pulse (Lens project "First Response"), countdown cut v2

Previous brief (first-person "I did a course once", 88 s, no music): [story-brief.v1.md](story-brief.v1.md).

**Project in one line** (checked against `First Response/Assets/Scripts/FirstResponse.ts`): a Spectacles Lens drill on a labelled virtual training manikin.
- Life-size ghost hands show where and how fast, then fade.
- You pinch in rhythm. Only timing is read; no depth is measured. You're coached to 100–120 a minute by a metronome ring at 110. The ghost comes back only when you drift.
- A scripted, synthetic-voice "simulated remote instructor" draws marks on the manikin.
- Three simulated triage cases, then a summary and Try again.

**Name on the film:** **Pulse**, "Your hands, guided." (from `.coordination/NAMES.md`). The in-Lens title card still says "First Response". It's real product UI, so we leave it.

## The six answers

1. **Whose moment?** You, at a café table. The man at the next table collapses. Someone calls for help. For the next two minutes it's you, and you freeze. You can't remember how fast to press, or where your hands go. The feeling is urgency, then hesitation.
2. **Why do today's options fail them?** Most people took a course once, years ago, and rhythm and hand position fade. A phone video shows someone else's hands on someone else's manikin. You have to look away to watch it, and you can't hold a phone while your hands are on a chest.
3. **The one reframing insight:** *Don't make people remember. Put the hands on the manikin, in their view, at real size. Let the hands go as soon as the person has it, and bring them back the moment they drift.* The repeatable line is **"The hands showed you once. Then they let go."**
4. **What makes it real?**
   - One continuous, uncut, real-time window recording of Lens Studio Interactive Preview: the whole drill twice.
   - The Lens's own sound: the 110/min metronome tick, presses, the lock chime and the instructor's captioned voice.
   - The real summary numbers from that run.
   - Real build evidence at the end: the design brief, the MCP call log, the Blender renders and the LEAF pass log.
   - No medical statistics, because we have none we've verified.
5. **The one strong example, start to finish:**
   - A first-timer's full drill: the ghost demo, then "Your hands now". They lock gold, drift slow, and the ghost comes back. They recover and gold re-locks.
   - Three triage cases. One wrong choice is explained in place and then corrected.
   - The summary with a gold burst.
   - Then **Try again**: the hands demonstrate once more, and the second round runs clean to "30 compressions done" as the timer reaches 0:00.
6. **How does the person end?** Steady instead of frozen. The heartbeat that opened the film has become the 110 beat under their own hands. Closing line: **"Two minutes. Now they're yours."**

## Choices

- **Hook shape: countdown.** A visible **2:00 timer** and a **heartbeat** start in the first second on "A man at the next table collapses". The timer is honest. It counts real film time, 2:00 at F 1.0 to 0:00 at F 121.0, over a take that plays uncut at 1×.
- **Register:** urgent, then calm resolve. The fast heartbeat (118/min) hands over to the Lens's own 110/min metronome when the ghost hands begin. The urgency becomes rhythm. At 0:00 the timer turns gold over a single warm chord, and a slow heartbeat (62/min) sits under the name card.
- **Music:** minimal. It's a synthesised percussion pulse at **exactly 110 bpm**, phase-locked to the Lens metronome. The render measures the first tick and lines the bed up with it. Kick only from "Your hands now", the full pulse from the gold lock, thinner under triage, and gone at the summary. There's no melody and no copyrighted audio.
- **Voice: one calm, assured instructor.** ElevenLabs **"Brian"** (premade; deep, resonant, comforting), `eleven_v3`, one continuous take split per line.
  - It's male and low, so it never blurs with the in-Lens instructor's brighter female "coral" voice.
  - It speaks to "you", as a good trainer would.
- **Narration share:** 13 lines, 47 s of 141 s, about a third. The Lens's voice and ticks carry the hero moment, the coaching and the triage. The narrator speaks only in the gaps, and is ducked under nothing important. The two exceptions: the Lens greeting is ducked under the hook (its caption stays on screen), and the replayed demo line in round 2 is ducked because the viewer has already heard it.
- **Tech in the story?** Not in the story. It gets a **14.5 s "built with CLAD" montage at the end**, after the timer resolves, as the winners did. The montage is real evidence only:
  - plan-lens brief;
  - Lens Studio MCP call log (296 calls);
  - Blender/MPFB hands and manikin (Compress morph 0↔1, flipped at 110 bpm);
  - LEAF `first_response_drill` PASSED.
- **Nearest reference:**
  - Aevy's short: a person in a moment in the first seconds, and the problem felt before the product.
  - SkyHangar and Footlight (WINNERS-PATTERNS): a hook line in the first 10 s, a process montage at the end, a ~2:20 runtime.
- **Real-world footage:** none. Everything is the Lens Studio Preview window (window-only capture) or a project file.
- **Length: 2:21 (141.0 s).** The timer needs 120 real seconds. The cold open takes 10 of them, so the hook and the Lens share the honest two minutes. The montage and name card add 18.5 s after 0:00. That's under the 3:00 cap and in the winners' 2:20–2:47 band.

## Beats

| # | Film | Beat | Line | Picture | Sound |
|---|---|---|---|---|---|
| 1 | 0:00–0:10 | **Moment** | c01 "A man at the next table collapses. Someone calls for help." c02 "Until it arrives, the first two minutes are yours." | Black, then the held first frame of the take: the empty evening plaza where the stage will appear, dimmed, with a slow push-in. A big **2:00** starts counting at 0:01 with "THE FIRST TWO MINUTES". | Fast heartbeat |
| 2 | 0:10–0:20 | **Failure** | c03 "Maybe you took a course once. Years ago. Do you remember how fast? Or where your hands go?" c04 "Here, the hands come to you." | A low hit on the cut. The timer shrinks to a corner pill. The mat and manikin grow in, then the title card, then the instructor badge and its caption. | Heartbeat under the Lens; greeting ducked |
| 3 | 0:20–0:29 | **Insight / hero** | *(narrator silent)*, then c05 "They show you once." | Ink circle and arrow. **Life-size interlocked ghost hands press with the ring at 110 while the chest dips**, then lift and fade. | The heartbeat gives way to the Lens metronome; the Lens says "Heel of one hand…" |
| 4 | 0:29–0:51 | **Proof: rhythm** | *(silent)*, then c06 "Drift, and they come back." at the drift | "Your hands now"; pinches; the ring goes gold ("That's the rhythm"); arms ink at 12; slowing down: amber Faster and the ghost returns; "A little faster"; back in band and gold again; "30 compressions done" | Pulse bed enters on the beat, full at the lock |
| 5 | 0:51–1:22 | **The harder part** | *(Lens carries it)* | Triage: three simulated cases; one wrong choice explained in place, then right; summary card with real numbers and a gold burst | Lens voice and SFX; the bed thins, then stops at the summary |
| 6 | 1:22–1:51 | **Payoff → second round** | c07 "The hands showed you once. Then they let go." c08 "Practise the first two minutes here. So your hands already know them." | Summary held; **Try again**; the hands demonstrate once more; the second round runs clean | A slow heartbeat, then the pulse returns on the new metronome phase |
| 7 | 1:51–2:02.5 | **Resolution** | c09 "Two minutes. Now they're yours." | "30 compressions done" in gold; the timer grows back to centre and reads **0:00 in gold** | A warm resolve chord |
| 8 | 2:02.5–2:17 | **Built with CLAD** | c10 "Pulse began as a plan-lens design brief." c11 "CLAD built it through the Lens Studio M C P." c12 "The hands and the manikin came from Blender. And LEAF tests the whole drill, start to finish." | `design-brief.md` → MCP call log scrolling → Blender hands plus the manikin chest flipping Compress 0/1 at 110 bpm → LEAF PASS lines | Quiet pulse |
| 9 | 2:17–2:21 | **Name** | c13 "Pulse. Your hands, guided." | Name card over the blurred last frame, with github.com/thExplorers42/pulse | Slow heartbeat, fade |

Shots and timecodes are in [edit-list.md](edit-list.md), and the words in [voiceover.md](voiceover.md).

## Disclosures (in upload.md and AUDIT.md, never in the film)

See [../video/upload.md](../video/upload.md). In short:
- AI coding agents built it, directed by the team.
- The narrator is synthetic (ElevenLabs Brian) and so is the in-Lens instructor (Azure gpt-4o-mini-tts "coral").
- Music and heartbeat are synthesised in code.
- The café collapse is spoken scene-setting only.
- The instructor and casualty states are simulated, and mouse clicks stand in for pinches.
- The hook holds one frame for 10 s. Otherwise the take is one uncut real-time recording.
- It's not medical advice.

## Stranger test (fill after the cut)

- Problem felt within about 10 s? It should be, from the timer, the heartbeat and c01–c02. TODO(lead): confirm.
- One repeatable line? "The hands showed you once. Then they let go."
- One example seen through to the payoff? Yes, if the take follows the operator script: two full rounds and three triage cases.
- Twist still a surprise? The ghost hands aren't named before they appear. c04 only says "the hands come to you".
- Not yet listened to by a human: everything. The narration take passed speech-to-text with no misses, except "plan-lens" heard as "planned lens", and the on-screen caption spells it. A local preview mix (fake take) also transcribed cleanly in order.
