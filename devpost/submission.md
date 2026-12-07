# Devpost submission draft: Pulse

> Draft. Not submitted. The lead fills each TODO(lead) item from the final evidence.

## Project name
Pulse

<!-- The Lens Studio project folder and the in-Lens title card keep the working name "First Response" (the folder is kept for history). -->

## Tagline (60 characters max)
Your hands, guided.

## Inspiration
Most people who took a first-aid course took it once, years ago. If they're asked to do it, the rhythm and the hand position are the first things to go. Many of us have also had the other moment: someone collapses, and you freeze, because you aren't sure enough to start.

The usual ways to refresh fail at the one point that matters. A video on a phone shows someone else's hands on someone else's manikin, and you can't watch a screen while your hands are busy on a chest. Hands-on courses are good but rare.

Glasses can fix exactly that gap. They can put the instructor's hands **on** the manikin in front of you, at real size, and put the rhythm where you are already looking.

Saurabh's earlier team project, Ink and Ivory, taught piano with a master's ghost hand that fades as you improve. Pulse brings that idea to a skill where confidence matters.

## What it does
> **Training simulation · not medical advice · call your local emergency number.**

Pulse is a Spectacles Lens for a CPR rhythm and triage drill on a labeled, virtual training manikin on the floor in front of you.

1. The mat and manikin arrive at real scale, labeled TRAINING MANIKIN. A safety line is printed on the mat and stays in view the whole time.
2. A badge labeled **SIMULATED REMOTE INSTRUCTOR** greets you in a captioned synthetic voice.
3. **The signature moment:** two translucent ghost hands, interlocked in a CPR grip, settle on the lower half of the breastbone. They press in time with a glowing metronome ring at 110 per minute, then lift away and fade: "Your hands now".
4. You pinch the chest in rhythm. Each pinch counts as one compression. The Lens measures only timing; **no depth is measured or claimed**. A readout shows the count, the rate and *Faster / Good rhythm / Slower*. A gauge tracks 100–120 per minute, and the ring turns gold and locks when you hold the band.
5. The ghost is adaptive. It stays away while you hold the band, comes back faintly to pace you when you drift, and fades again when you recover. "Show me again" replays it.
6. The instructor draws its marks in place on the manikin as it speaks: a circle, an arrow onto the breastbone, and "Keep arms straight · shoulders over hands".
7. A three-case triage drill follows, with simulated casualty states. You check responsiveness and breathing, then choose. A wrong choice is explained in place and you retry.
8. A drill summary appears at the manikin, with compressions, average rate, % in band, best streak and triage score. A gold burst plays, and **Try again** restarts the drill.

The rate and hand position follow commonly published lay-rescuer guidance from the AHA 2020 Guidelines and ERC Guidelines 2021 (cited in the README). This is a practice aid, not a course or a certification.

## How we built it
**Pipeline:** plan-lens → `devpost/design-brief.md` → CLAD via the Lens Studio MCP → LEAF.

- **Planning:** we used the Devpost Learn `plan-lens` skill to write the design brief, which has seven done criteria checkable in Interactive Preview.
- **Building:** Claude Code agents built the Lens with the CLAD (ls-clad) plugin against our own Lens Studio 5.25.1 instance, through its Lens Studio MCP endpoint.
  - A small JSON-RPC client logs every MCP call to `evidence/mcp-calls.log`: **296 calls**. Tools used include CapturePanelScreenshotTool (105), MovePreviewCamera (64), asset-graphql, PreviewPanelTool, RunAndCollectLogsTool, scene-graphql, run_leaf_scenario (13), RecompileTypeScriptTool, FontSelector and IconSelector.
- **The Lens itself:** one TypeScript component builds the stage at runtime:
  - procedural rings, ink strokes, gauge and cards;
  - InteractionKit pinch targets and UI Kit buttons;
  - a World Query floor hit test, with a fallback;
  - a phase machine that choreographs the greeting, demo, practice, triage and summary.
- **Ghost hands:** MPFB/MakeHuman CC0 hands posed in an interlocked CPR grip by our Blender script (24,000 triangles plus a 24,000-triangle glow shell), in a translucent cyan guide material. Their opacity follows your rhythm. InteractionKit hand meshes remain only as a code fallback.
- **Assets:**
  - The manikin is built by a headless Blender script from an MPFB 2 / MakeHuman CC0 body. It's cut to a torso, remeshed into a smooth manikin shell (32,536 triangles), and baked with color and AO.
  - The mat (3,432 triangles) uses the ambientCG Fabric030 CC0 texture. The AED trainer case (7,276 triangles) is modeled in script and carries no brand.
  - The instructor's 11 lines are Azure OpenAI gpt-4o-mini-tts (voice "coral"), loudness-normalized.
  - All 15 sound effects are synthesized from scratch by our own numpy script.
- **Testing:** a LEAF scenario, `first_response_drill`, drives the whole drill with LEAF's simulated hand. It asserts the labels, the 30 s signature moment, the rate bands, the ghost fading and returning, that no depth claim appears anywhere, the triage recovery path, the summary and Try again. It passed 3/3 consecutive runs on the final build, 57–58 s each.

## Challenges we ran into
- **Honesty about the stand-in:** real CPR is a two-handed, whole-body motion, and a pinch is a stand-in for timing only. We kept the wording strict, with "Timing only · no depth measured" on the readout. The LEAF test fails if any other text on stage mentions depth.
- **No ground in Preview:** Preview's World Query never returned a floor hit for us, so the Lens falls back after 1.5 s to an assumed floor 170 cm below the eye.
- **Floor content on a 32°×37° field of view:** the manikin sits on the floor. We placed it about 85 cm ahead and tilted the readouts toward eyes that are looking down, so the chest, ring and readout fit in one glance while kneeling.
- **The additive display:** dark renders transparent, so every guide, label and panel had to be bright. That includes the ghost hands, the instructor ink and the safety line.
- **Choreography:** the greeting, demo, annotations and voice lines must never overlap, and a restart must cancel every pending timer. We used a generation counter so stale callbacks drop out.
- **Colours at half brightness:** a grey default texture on the guide material multiplied every colour by about one half. We turned off the base texture on our unlit guide material and the colours came back to full strength.

## Accomplishments that we're proud of
- The ghost-hands handover. Hands that show you, press with you, then let go when you have it. It happens within about 18 s of opening the Lens.
- An adaptive ghost that responds to your rhythm while you're doing it, not only between rounds.
- A complete drill, not a demo. It has onboarding, a core loop, coaching, a triage drill with a recovery path, a summary with real numbers from your session, and Try again.
- Every stand-in is labeled on screen: TRAINING MANIKIN, SIMULATED REMOTE INSTRUCTOR · scripted · synthetic voice, SIMULATED STATES, TRAINING DEVICE ONLY, and the always-visible safety line.
- `first_response_drill` passed 3/3 consecutive runs on the final build, 57–58 s each (evidence/leaf/runs-16-18.log).

## What we learned
- A ghost hand teaches best when it gets out of the way. Fading it while you're in step, and bringing it back when you drift, makes the rhythm yours instead of something you copy.
- For a body skill, "where you are already looking" is the whole design. The ring, the readout and the instructor's marks all live on the chest, not on a floating panel.
- Labeling a stand-in clearly makes the product more credible, not less.
- Driving Lens Studio through MCP with a logged client makes the build process visible: every compile, capture and log check is on record.

## What's next
- **A real manikin with hand tracking:** read compression timing from your actual hands on a real training manikin, instead of pinches.
- **A real two-device remote instructor:** a live instructor on a second Spectacles or phone, using Connected Lenses, who draws the same arrows and circles in place and talks to you.
- **Validation with a certified-course partner:** have a certified CPR course provider review the wording and the drill flow, and test whether the drill helps learners hold the rhythm between classes.
- More triage cases, and a "from memory" round with no ghost at all.

## Built with
clad, lens-studio, lens-studio-mcp, specs, spectacles-interaction-kit, spectacles-ui-kit, leaf, world-query, typescript, claude-code, blender, mpfb, makehuman, ambientcg, azure-openai, python, numpy

## Gallery
Images and captions, in order: see `devpost/gallery.md`.

## Links
- Video: devpost/video/final.mp4 (2:43). YouTube link: TODO(coordinator)
- Repo: https://github.com/thExplorers42/pulse

## AI and disclosures (also in the README)
- Claude Code agents wrote the code and docs, using CLAD and the Lens Studio MCP.
- The instructor voice is synthetic (Azure OpenAI gpt-4o-mini-tts, "coral") and labeled as such in the Lens.
- No generative 3D. Pre-existing code: none beyond the Lens Studio template and packages.
- Design ideas are credited to Ink and Ivory, *Skill-Adaptive Ghost Instructors* (arXiv 2603.06253), and our sibling Lens Quarter Turn (InteractionKit hands in a ghost material, now only the code fallback).
- Simulated, and labeled in the Lens: the remote instructor (scripted, synthetic voice), the casualty states, and compressions (a pinch stands in; timing only, no depth). Not medical advice.
