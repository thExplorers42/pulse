---
status: draft
---

# Design brief: First Response

<!-- Written with the plan-lens template. Saurabh authorized the agent to answer the interview on his behalf, so every choice he did not state himself is marked (assumption). Values taken from the design rules are marked (default). -->

> **Training simulation · not medical advice · call your local emergency number.** This Lens is a drill and rhythm trainer on a labeled training manikin. It does not measure compression depth, does not certify anyone, and does not replace a certified first-aid course.

## The one spatial moment
You kneel beside a real-scale CPR training manikin lying on a mat on the floor. Two translucent ghost hands settle, one on top of the other, onto the lower half of its breastbone. They press twice in time with a glowing metronome ring on the chest, then lift away and fade ("Your hands now"). You pinch the chest in rhythm, and the ring turns gold and locks while your rate stays between 100 and 120 per minute. When you drift, the ghost hands come back faintly to pace you, then fade again.

## Why it belongs on glasses
- Uses: **draws in the world** (hand position, rhythm ring and instructor marks sit on the manikin's chest at real scale) and **leaves your body free** (both hands stay on the manikin, eyes stay on the chest, the coaching comes to you).
- Why it's better than the phone or laptop version: a phone video shows hands on *someone else's* manikin; you have to look away to watch it, and you can't hold a phone while compressing. Here the guidance is drawn on the exact spot where your hands go, and the rhythm feedback is where you are already looking. (assumption)

## Product or overlay
- Type: **product** — a drill simulator. The manikin, the casualty states and the instructor are all part of the training scenario.
- What the real version would sense: a real manikin under your hands, real hand position and compression timing from hand tracking, and a live remote instructor on a second device.
- Stand-ins for the preview (each is labeled in the Lens):
  - **Manikin:** a virtual training manikin on a virtual training mat, labeled "TRAINING MANIKIN".
  - **Compressions:** each pinch on the chest target counts as one compression. Rate comes from the time between pinches. **No depth is measured or claimed.**
  - **Remote instructor:** a scripted "SIMULATED REMOTE INSTRUCTOR" badge that draws pre-scripted annotations (arrow, circle, "keep arms straight") and speaks pre-generated synthetic-voice lines. There is no live link and no AI at runtime.
  - **Casualty states:** the triage cards show *simulated* states (responsive yes/no, breathing yes/no). Nothing is sensed.

## Where things live
- Where the user is looking during the main task: down at the manikin's chest, about 60–80 cm from the eyes while kneeling. (assumption)
- **Training mat + manikin:** on the floor, about 85 cm in front of the user's start position (as built), long axis left-to-right, head to the user's left. Manikin ≈ 85 cm head-to-hips, chest surface ≈ 22 cm above the floor. Real scale.
- **Compression target + metronome ring:** on the lower half of the sternum, ring ≈ 16 cm across, hovering 1 cm above the chest.
- **Ghost hands:** stacked on the compression point, at real hand size (InteractionKit hand mesh).
- **Rate readout:** beyond the chest and to the learner's right (as built: 24 cm right, 22 cm beyond, ≈ 47 cm above the floor), facing the learner: count, rate per minute, "Faster / Good rhythm / Slower", a 80–140 gauge with the 100–120 band, and "Timing only · no depth measured".
- **Simulated remote instructor:** a small badge with a portrait ring and caption, beyond the manikin on the learner's left (as built: 30 cm left, ≈ 46 cm above the floor), facing the user. Captions ≤ 32 characters per row, 2 rows. (default)
- **Instructor annotations:** drawn in place on and around the manikin (an arrow onto the sternum, a circle around the compression point, a "keep arms straight" note with a vertical guide line).
- **Triage card:** stands beyond the torso, slightly right, where the readout was (the readout hides during triage), facing the user, with three big choice buttons (36 cm wide).
- **Safety banner:** printed along the near edge of the mat, facing the user, always visible while the manikin is in view: "Training simulation · not medical advice · call your local emergency number".
- Comfort: everything sits inside a ≈ 90 × 75 cm area at 0.6–1.2 m, below eye level, sized to fit the SPECS display field of view from a kneeling position (checked in Preview, where content outside the display is clipped). (default)
- Preview scene: **Evening Outdoor**: an open plaza, so the floor ahead is clear.

## Hands and input
- **Compress:** pinch the big chest target (≈ 16 cm ring, invisible hit slop) repeatedly. Each pinch = one compression.
- **Triage choices / Start / Try again / Show me again:** pinch big UI Kit buttons or chips (≥ 22 mm, here 5–8 cm).
- **Check responsiveness / breathing (triage):** pinch the shoulder or chest hotspot on the manikin.
- Targets are big and highlight when aimed at.
- Voice: none. The instructor speaks; the learner only pinches.

## When things show
- **Title → instructor greeting → ghost demo** (choreographed, never overlapping; a pinch skips).
- **Ghost hands:** show during the demo; fade when you start; return faintly only while your rate is out of band; leave entirely once you hold the band for 5 compressions. "Show me again" replays them.
- **Metronome ring and rate readout:** only during the compression round.
- **Instructor annotations:** drawn at the moment they are spoken, then fade after ≈ 4 s.
- **Triage card:** only during the triage drill; feedback appears in place on the card.
- **Summary:** replaces the card at the end. "Try again" restarts.
- **Safety banner:** always.
- If something needs attention out of view: the instructor's voice and chime play spatially from the badge. (default)

## Done criteria
Each one can be checked in Lens Studio's Interactive Preview with the mouse.
1. **Arrival + label:** on start, the mat and manikin grow in at real scale ≈ 75 cm ahead on the floor, with the "TRAINING MANIKIN" label and the always-on safety banner readable.
2. **Signature moment:** within 30 s, two ghost hands settle on the lower half of the sternum, press in rhythm with the metronome ring, then fade with "Your hands now".
3. **Compression coaching:** pinching the chest target counts compressions and shows the live rate per minute with "Faster" (< 100), "Good rhythm" (100–120) or "Slower" (> 120); the ring turns gold while in band. No depth is shown or claimed.
4. **Adaptive ghost:** when the rate leaves the band, the ghost hands return faintly and pace the correct rhythm; they fade again once back in band.
5. **Simulated remote instructor:** a labeled "SIMULATED REMOTE INSTRUCTOR" badge draws an arrow / circle / "keep arms straight" annotation in place on the manikin and plays a matching synthetic-voice line with a caption.
6. **Triage drill (recovery path):** three simulated casualty cards; each needs checks (responsive? breathing?) and a pinch choice. A wrong choice gets an immediate in-place explanation and a retry; a right choice gets a confirmation.
7. **Finale + try again:** a drill summary at the manikin (compressions, average rate, % of compressions in band, best in-band streak, triage score) with a celebratory burst, and "Try again" resets to the start.

## Out of scope
- Compression depth, recoil, hand-placement sensing, ventilation/rescue breaths, AED operation (the AED trainer case is a set-dressing prop), paediatric CPR.
- A real two-device remote-instructor link, live AI, voice input.
- Any certification, scoring against clinical standards, or real emergency use.

## Risks and open questions
- Real CPR is a two-handed, whole-body motion; a pinch is a stand-in for timing only. Feel unproven on glasses; real hand tracking during compressions is unknown.
- Floor content at 75 cm needs the user to kneel or look down steeply on a 32°×37° field of view; the preview demo kneels the camera. (assumption)
- Medical content: every line is generic lay-rescuer training wording (100–120 per minute, call the local emergency number), cited in the README, and always labeled as a training simulation.

## Build notes for CLAD
- Build for SPECS so it runs and can be demonstrated in Lens Studio's preview. No SPECS device is available.
- Use Spectacles Interaction Kit (SIK) and UI Kit for all interactions, so they work with the mouse in Interactive Preview and with LEAF.
- Build any stand-in exactly as described above, and keep it obvious in the scene.
- Use real-world scale in centimeters. Keep content inside the user's view during the main task.
- The display is additive: black renders as transparent. Don't rely on black or very dark content to be seen; keep text light and readable from where the user stands.
- Get the basic flow working first, then add detail.
- Write LEAF scenarios for each done criterion, run them in preview, and report which pass. Say which criteria have no test.
- Don't record, identify, or follow people.

## After the build: judge it
This part is for you, after CLAD finishes.

1. **Does it work?** Ask your agent which LEAF tests passed and which done criteria have no test.
2. **Walk around it.** Open the preview in Interactive Preview. Use WASD to move, Q and E to go down and up, and right-drag (or hold Shift) to look around. Clicking acts as a pinch. Stand where a user would and look at the task.
3. **Ask the three questions.**
   - Does it use what I'm looking at?
   - Does it put something in my space, where it belongs?
   - Does it free my hands or let me keep my eyes up?
   - Would it be just as good on a phone? If so, what would make it need the glasses?
4. **Check comfort.**
   - Everything I need is in view while I do the task. Nothing sits at the edges, behind me, or stuck to my face.
   - Every control is within reach of someone standing there.
   - Text reads easily from where I stand. No dark UI disappearing.
   - Things show when needed and get out of the way.
5. **Label what you know.** Write "logic proven" next to anything the tests and preview show working, and "feel unproven" next to anything only real glasses could tell you (comfort over time, real hand tracking, real recognition).
6. **Fix with design notes, not code.** Tell your agent what to change in design terms, for example: "Move the step card 15 cm lower and next to the pan. Make the Next button twice as big. Re-run the tests." If a fix takes under a minute, like nudging a panel, do it yourself in the scene.
7. **Submit.** Record a video under 3 minutes of your Lens in the preview, public on YouTube. Make your repo public with your Lens Studio project and this `devpost/` folder. Details are on the hackathon site: https://learn-specs.devpost.com/resources
