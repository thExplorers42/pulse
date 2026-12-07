# Pulse

**Your hands, guided.**

When you have to start CPR and your course was years ago, Pulse puts an instructor's ghost hands on the training manikin in front of you, presses with you at 110 per minute, then lets go when the rhythm is yours.

**[Watch the film (2:43)](TODO-lead-youtube-link)** · **[Repo: github.com/thExplorers42/pulse](https://github.com/thExplorers42/pulse)**

*A SPECS Lens for CPR rhythm and triage practice on a training manikin, built and tested in Lens Studio Preview. The Lens Studio project folder and the in-Lens title card still use the working name "First Response"; the folder is kept for history.*

**Who it's for:** people who took a first-aid course years ago and no longer trust their rhythm, and instructors who want learners to get more repetitions between hands-on classes.

> **Training simulation · not medical advice · call your local emergency number.** This is a practice aid for rhythm and first decisions. It doesn't measure compression depth, it isn't a certification, and it doesn't replace a certified CPR course.

## For judges

| Criterion | What to look at | Where | Time |
|---|---|---|---|
| Presentation | The handover, your turn, the ghost coming back, triage, summary | The film | 2:43 |
| Design | The full drill and the glasses-specific choices | What it does; Designing for the glasses | 3 min |
| Innovation | Ghost hands that fade while you hold the rhythm and return when you drift | What it does, step 5 | 1 min |
| Technical | plan-lens → design brief → CLAD via the Lens Studio MCP (296 logged calls) → LEAF | How we built it; repo `evidence/` | 3 min |
| Honesty | What is real, simulated and untested | The box at the end | 1 min |

## Inspiration

**Mission: expert hands for any bystander, anywhere, in the minutes that decide a life.** When someone collapses, the person beside them is rarely trained, and they have about two minutes. Pulse is a first, honest step: a rhythm and triage drill on a training manikin, so your hands already know what to do. It is a training simulator, not a medical device.

In an emergency, the first few minutes matter most. Every year in the US, about 350,000 people have a cardiac arrest outside a hospital, and fewer than half get CPR from someone nearby, though immediate CPR can double or triple survival (American Heart Association). The person standing next to someone who has collapsed is usually not a paramedic. Often they took a first-aid course once, years ago, and now they aren't sure enough to start.

When people try to refresh, the usual options miss the point that matters. A phone video shows someone else's hands on someone else's manikin. You can't watch a screen while your hands are busy on a chest. Hands-on courses are good, but most people only get to one rarely.

So we asked a smaller question than "beam a paramedic into the street". What if an instructor's hands could sit on the manikin in front of you, at real size, and press with you until you have the rhythm? Glasses can draw right where your hands go, and your hands stay free.

The idea of a ghost hand that fades as you improve comes from Ink and Ivory, an earlier team project of Saurabh's that taught piano. We wanted to try it on a skill where confidence really matters.

That's Pulse: your hands, guided.

## What it does

It's a **training drill on a virtual training manikin**, not a tool for real emergencies. It runs in Lens Studio's Interactive Preview. We haven't tried it on a SPECS device yet.

**1. Arrival.** A padded mat and a real-size manikin grow in on the floor about 85 cm in front of you. The manikin is tagged **TRAINING MANIKIN**. A generic AED trainer case next to it reads **TRAINING DEVICE ONLY**. A safety line is printed along the near edge of the mat and stays there the whole time.

**2. A simulated instructor.** A small badge floats above the manikin's head. It says **SIMULATED REMOTE INSTRUCTOR · scripted · synthetic voice**. The voice is pre-recorded text-to-speech, every line is captioned, and there is no live person on the other end.

**3. The ghost hands.** Two translucent hands, interlocked in a CPR grip, settle onto the lower half of the breastbone, one on top of the other. A circle and an arrow are drawn on the spot. A ring pulses at 110 beats per minute and the hands press in time with it. Then they lift, fade, and the readout says **Your hands now**. This happens about 18 seconds after the Lens opens.

**4. Your turn.** Each pinch on the chest counts as one compression. The Lens only looks at the **time between pinches**. A readout beyond the chest shows the count, your rate per minute, and **Faster**, **Good rhythm** (100–120) or **Slower**. A gauge shows where you are in the band. Hold the band for five compressions and the ring turns gold and locks. The readout always says *Timing only · no depth measured*.

**5. The ghost lets go.** While you stay in rhythm, the ghost hands fade away. If you drift, they come back faintly and pace you, then fade again once you're back. **Show me again** replays the demo any time.

**6. Marks in place.** The simulated instructor draws its marks on the manikin as it speaks. There's a circle on the compression point, an arrow onto the breastbone, and at compression 12 a **Keep arms straight · shoulders over hands** note. If your pace slips, it says *A little faster* or *Ease off a little*.

**7. Triage drill.** Three cards with **simulated** casualty states. For each one you **Tap & shout**, then **Check breathing**, then choose what to do. A wrong choice is explained right on the card and you try again:
- not responding, not breathing normally: call, then start CPR;
- not responding, but breathing: call, then the recovery position;
- responding and breathing: no CPR; stay, reassure, call if needed.

**8. Summary.** You see your compressions, average rate, percentage inside 100–120, best in-band streak and triage score. These numbers come from your own pinches and answers in that session. Four gold rings burst from the chest, and the instructor closes with *In a real emergency, call your local emergency number.* **Try again** restarts the drill.

The wording follows commonly published lay-rescuer guidance (AHA 2020, ERC 2021; links in the README). The Lens uses no camera, microphone, network or AI while it runs.

## Designing for the glasses

- **Narrow field of view (about 32°×37°).** You kneel and look down at a chest about 85 cm away. The chest, ring, readout and instructor badge all fit in one glance: the readout sits just beyond the chest, the badge just above the head, both tilted toward eyes that are looking down.
- **Additive display.** Black renders as transparent, so every guide, label and panel is built from bright colours and bright edges. The ghost hands carry an additive glow shell so their outline reads on the manikin and on the floor.
- **Hands free.** All guidance sits on the manikin or comes through the instructor's voice. You never hold or look at a separate screen.

## How we built it

**Pipeline:** plan-lens → `devpost/design-brief.md` → CLAD via the Lens Studio MCP → LEAF. The plan-lens interview produced a design brief with seven done criteria, each checkable with the mouse in Interactive Preview. CLAD built the Lens through the Lens Studio MCP, and a LEAF scenario checks the criteria end to end.

- **Lens Studio 5.25 Interactive Preview** with the Spectacles target. One TypeScript component builds the stage at runtime: the rings, ink strokes, gauge, cards, and a phase machine that runs greeting, demo, practice, triage and summary in order.
- **InteractionKit** for the pinch targets and **UIKit** for the buttons, so everything works with the mouse in Preview and with LEAF's simulated hand.
- **Claude Code drove the whole build** through **CLAD** (the ls-clad skills and agents) and the **Lens Studio MCP**. A small client of ours logs every MCP call, with the tool name, duration and result, to `evidence/mcp-calls.log`. It holds **296 calls**: 105 preview screenshots, 64 camera moves, 39 scene and asset queries, 19 preview runs, 16 LEAF calls (13 scenario runs), 12 compiles and more. Saurabh directed the design and set the quality bar.
- **LEAF** testing. One scenario, `first_response_drill`, plays the whole drill with a simulated hand. It checks the labels, the ghost handover within 30 s, the rate bands, the ghost fading and coming back, the instructor marks, the triage retry path, the summary and Try again. It also fails if any text on stage claims to measure depth.
- **3D assets from our own headless Blender scripts.**
  - **Manikin:** built from an **MPFB 2 / MakeHuman** CC0 base body, cut to a torso and head, and remeshed into a smooth shell. It's **32,536 triangles**, with a small "Compress" morph so the chest dips with each press (visual only).
  - **Mat:** our own geometry, **3,432 triangles**, with the **ambientCG Fabric030** CC0 fabric texture, tinted blue-grey.
  - **AED trainer case:** modeled from scratch, **7,276 triangles**, with no brand.
  - **Ghost hands:** MPFB/MakeHuman CC0 hands, posed interlocked in a CPR grip in Blender: **24,000 triangles**, plus a 24,000-triangle rim shell for the glowing edge. Our first version used the InteractionKit hand meshes in a ghost material; they remain only as a code fallback.
- **Text:** the **Atkinson Hyperlegible** font (OFL), picked for legibility.
- **Voice:** 11 instructor lines from **Azure OpenAI gpt-4o-mini-tts**, voice "coral", loudness-normalized.
- **Sound:** all 15 sound effects are **synthesized locally** by our own script. No samples are used.

## Challenges we ran into

- **No ground in Preview.** Preview's World Query never returned a floor hit for us, so the Lens couldn't find the floor. After 1.5 s it falls back to an assumed floor, 170 cm below the eye, and it says which one it used. On a device it would try the real hit first.
- **The placement race.** The floor search finishes a moment after the Lens starts. If the camera had moved by then, the manikin landed somewhere else. Now we anchor the stage to where you stood at the start, and drop any hit that arrives late.
- **Everything looked dull.** Our guide colours came out at about half brightness. The cause was a grey default texture on the material, which multiplied every colour by about one half. We turned off the base texture on our unlit guide material (and gave the instructor icon its own textured material), and the colours came back to full strength.
- **Dark means invisible.** On an additive display, black renders as transparent. Every guide, label, panel and the ghost hands had to be built from light and bright edges, not dark fills.
- **Fitting the field of view while kneeling.** The SPECS display covers a small part of what you see. The chest, ring, readout and instructor badge all had to fit in one glance from a kneeling position, about 85 cm away. We moved and tilted panels many times, using screenshots from a kneeling preview camera.
- **Honest wording.** A pinch is not a compression. We kept the copy strict ("Timing only · no depth measured") and made the test fail on any other depth claim.
- **Test timing under load.** LEAF's simulated pinches can arrive late when the machine is busy. In one run the scheduler fell 34–72 ms behind and resynced, and that run took 61 s instead of 58 s. The rate checks have enough margin that the run still passed.

## Accomplishments that we're proud of

- **The handover.** The hands show you, press with you, then let go. It's the one moment we wanted people to remember, and it happens in the first 20 seconds.
- **A ghost that adapts while you work**, not just between rounds.
- **A complete drill:** onboarding, practice with coaching, triage with a retry path, a summary built from your own numbers, and Try again.
- **Every stand-in is labeled in the Lens:** TRAINING MANIKIN, SIMULATED REMOTE INSTRUCTOR · scripted · synthetic voice, SIMULATED STATES, TRAINING DEVICE ONLY, and the safety line that never leaves.
- **Tested end to end.** `first_response_drill` passed **3/3 consecutive runs on the final build, 57–58 s each**.

## What we learned

- **Under stress, prompts must be short, loud and obvious.** "Faster", "Good rhythm", "Your hands now". One idea at a time, right where you're looking.
- **A guide teaches best when it gets out of the way.** Fading the ghost while you're in step makes the rhythm yours, not something you copy.
- **For a body skill, "where you're already looking" is the whole design.** The ring, readout and marks live on the chest, not on a floating panel.
- **Clear labels make it more credible, not less.** Saying "simulated" up front lets people trust the parts that are real.
- **Logged MCP calls and repeatable tests let us keep changing things** without guessing what broke.

## What's next

- **Try it on real SPECS glasses**, with real floor detection, comfort over a full drill, and real hand tracking.
- **Real hands on a real manikin.** Read compression timing from hand tracking on a physical training manikin, or from a manikin with its own sensors, instead of pinches.
- **A real remote instructor.** A live instructor on a second device, for example through Connected Lenses, drawing the same marks in place.
- **A review by a certified course provider**, of the wording and the drill flow, and a check of whether it helps learners hold the rhythm between classes.
- **More triage cases**, and a "from memory" round with no ghost at all.

## Built with

clad, lens-studio, lens-studio-mcp, specs, spectacles-interaction-kit, spectacles-ui-kit, leaf, world-query, typescript, claude-code, Blender, MPFB 2, MakeHuman, ambientCG, Atkinson Hyperlegible, Azure AI Foundry, gpt-4o-mini-tts, Python, NumPy

> **What is real vs simulated**
>
> **Real:** the Lens, its interactions and the LEAF test running in Lens Studio Preview. Your rate and summary numbers come from your own pinch timing and answers.
>
> **Simulated:** the training manikin is virtual. The remote instructor is scripted, with a synthetic voice (Azure gpt-4o-mini-tts "coral"). The casualty states are made up, and a pinch stands in for a compression (timing only, no depth).
>
> **Untested:** it hasn't run on a SPECS device yet. Preview has no ground hit, so the floor there is assumed 170 cm below eye. Not a certification and not medical advice.

**Team:** Saurabh Gupta, Shiwani Mishra
