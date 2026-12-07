<img src="assets/icon.svg" width="64" height="64" alt="">

# First Response

**Ghost hands show you where to press and hold the rhythm on a training manikin, then let go when you have it.** First Response is a Snap Spectacles Lens for a CPR rhythm and triage drill. It runs on a labeled, virtual training manikin on the floor in front of you.

> **Training simulation · not medical advice · call your local emergency number.**
> This Lens is a drill and rhythm trainer. It does not measure compression depth, does not certify anyone, and does not replace a certified first-aid or CPR course.

> Status: built and verified in Lens Studio 5.25.1 Interactive Preview. It hasn't been tested on Spectacles hardware. The Devpost planning brief ([devpost/design-brief.md](devpost/design-brief.md)) is still a draft.

- Demo video: TODO(lead) YouTube link
- Devpost: TODO(lead) link

## What it does

1. **Arrival:** a training mat and a real-scale manikin grow in on the floor about 85 cm ahead of you (the Lens looks for the floor with World Query and assumes a 150 cm eye height if it can't find it). The manikin is tagged **TRAINING MANIKIN**, a generic AED trainer case beside it reads **TRAINING DEVICE ONLY**, and a safety line is printed along the near edge of the mat: *Training simulation · not medical advice · call your local emergency number*. It stays visible the whole time.
2. **Title:** a card names the drill (*First Response · CPR rhythm & triage drill*) and gives one instruction: *Kneel beside the manikin*.
3. **Simulated instructor greeting:** a small badge floats above the manikin's head. It shows a portrait icon, the label **SIMULATED REMOTE INSTRUCTOR** and the note *scripted · synthetic voice*. A pink ring pulses while it speaks, and every line is captioned.
4. **Ghost-hands demo (the signature moment):** two translucent cyan hands settle, one on top of the other, onto the lower half of the breastbone. A pink circle and an arrow are drawn on the spot, a metronome ring pulses at 110 beats per minute, and the hands press six times in time with it. Then they lift, fade, and the readout says **Your hands now**. This happens about 10 to 18 s after the Lens opens.
5. **Compression coaching:** each pinch on the chest target counts as one compression. The Lens reads only the time between pinches:
   - The readout beyond the chest shows the count (out of 30), the rate per minute, and **Faster** (under 100), **Good rhythm** (100 to 120) or **Slower** (over 120).
   - A rate gauge needle slides along a band from 80 to 140 per minute.
   - Hold the band for five compressions and the ring turns gold and locks (**Good rhythm · locked**).
   - The readout always says *Timing only · no depth measured*.
6. **Adaptive ghost:** the ghost hands fade out while you hold the band. If you drift out of it, they come back faintly and pace the correct rhythm, then fade again when you're back in. **Show me again** replays the demo at any time.
7. **Instructor annotations:** the simulated instructor draws its marks in place on the manikin as it speaks, then fades them. These are a circle around the compression point, an arrow onto the breastbone, and at compression 12 a **Keep arms straight · shoulders over hands** note with a vertical guide line. If your rate drifts, it says *A little faster* or *Ease off a little*.
8. **Triage drill:** three simulated casualty cards. For each one you **Tap & shout** (a ring pulses at the shoulder) and **Check breathing** (a 2 s scan over the chest). The card then shows the simulated state, and you pick one of three choices. A wrong choice shakes the card and explains why in place, and you try again. A right choice confirms the reasoning:
   - *Adult collapsed on the floor:* no response, not breathing normally. Call, then start CPR.
   - *Adult found slumped in a chair:* no response, but breathing. Call, then use the recovery position.
   - *Adult sat down, feeling faint:* responds and breathes. No CPR. Stay, reassure, and call if needed.
9. **Drill summary and finale:** the card shows compressions, average rate, the percentage of compressions inside 100 to 120, your best in-band streak, and your triage score (first-try answers out of 3). Four gold rings burst from the chest, and the instructor closes with *In a real emergency, call your local emergency number.* **Try again** restarts the drill from the demo.

All guidance sits on the manikin, at the spot it's about: the ring on the breastbone, the hands on the ring, the marks on the body, and the readout just beyond the chest. Content uses bright colors because black renders transparent on the additive display. The Lens uses no camera, recognition, microphone, network or AI at runtime, and keeps all state in the session.

## Who it's for

- People who took a first-aid course years ago and no longer trust their sense of the rhythm.
- People who once stood frozen at an emergency and want to be the one who knows what to do next time.
- Course instructors and community groups who want learners to get more repetitions between rare, hands-on classes.

It is a practice aid for the rhythm and the first decisions. It is not a course and not a certificate.

## Why glasses

- **It draws in the world at real size.** The hand position, the rhythm ring and the instructor's marks sit on the manikin's chest, at the exact spot where your hands go. A phone video shows hands on *someone else's* manikin.
- **It leaves your body free.** Both hands stay on the manikin, and your eyes stay on the chest. You can't hold a phone or look away at a screen while you compress. Here the rhythm feedback is where you are already looking, and the instructor's voice comes to you.

## What is real and what is simulated

| Part | In this Lens | What a real version would use |
|---|---|---|
| Compressions | **Simulated.** Each pinch on the chest target counts as one compression, and the rate comes from the time between pinches. **No depth, recoil or hand position is measured, and none is claimed.** | Hand tracking on a real manikin, or a manikin with its own sensors |
| Manikin, mat, AED case | **Virtual**, labeled TRAINING MANIKIN and TRAINING DEVICE ONLY. The AED is a set-dressing prop; there's no AED step. | A real CPR training manikin on the floor |
| Remote instructor | **Scripted.** Pre-written lines, pre-generated synthetic voice (Azure OpenAI TTS), pre-drawn annotations. There's no live link, no real person and no AI at runtime. The badge says SIMULATED REMOTE INSTRUCTOR. | A live instructor on a second device, for example via Connected Lenses |
| Casualty states | **Simulated** values written on the triage cards. Nothing is sensed. The card header says SIMULATED STATES. | Instructor-set scenarios |
| Floor placement | Real World Query hit test when available; otherwise an assumed eye height | Same |
| Summary numbers | Real: computed from your own pinch timing and triage answers in this session | Same, plus depth and recoil from sensors |

## Medical guidance this follows

The Lens uses only generic lay-rescuer training wording:

- **Rate:** 100 to 120 compressions per minute for adults.
- **Hand position:** the heel of one hand on the lower half of the breastbone (sternum), with the other hand on top, arms straight and shoulders over the hands.
- **Triage logic:**
  - Unresponsive and not breathing normally: call your local emergency number and start CPR.
  - Unresponsive but breathing normally: call, and put them in the recovery position.
  - Responsive: stay with them, reassure them, and call if needed.

These match commonly published guidance:

- American Heart Association, *Highlights of the 2020 American Heart Association Guidelines for CPR and ECC*: https://cpr.heart.org/-/media/CPR-Files/CPR-Guidelines-Files/Highlights/Hghlghts_2020_ECC_Guidelines_English.pdf
- Panchal et al., *Part 3: Adult Basic and Advanced Life Support: 2020 American Heart Association Guidelines for CPR and ECC*, Circulation 2020: https://doi.org/10.1161/CIR.0000000000000916
- Olasveengen et al., *European Resuscitation Council Guidelines 2021: Basic Life Support*, Resuscitation 161 (2021) 98–114: https://doi.org/10.1016/j.resuscitation.2021.02.009

**This is not a certification, and it isn't medical advice.** Guidelines differ by country and are updated over time. To learn CPR properly, take a certified course with hands-on practice from a qualified instructor. In an emergency, call your local emergency number and follow the dispatcher's instructions.

## Run it

1. Open `First Response/First Response.esproj` in **Lens Studio 5.25.1** or later, with the Spectacles target.
2. In the Preview panel, choose the **Spectacles Interactive Preview**, with the **Evening Outdoor** simulated scene (an open plaza: the floor in front of you is clear, and a public-space collapse is the story).
3. **Kneel the camera:** the manikin is on the floor about 85 cm ahead. Lower the preview camera, or tilt it down, so the chest fills the middle of the view. For the recording we used the Lens Studio MCP `MovePreviewCamera` tool on Preview 1 with `reset`, `setPosition {x: 0, y: -50, z: 30}` and `rotate {pitch: -32}`: roughly a learner kneeling at the manikin's side. Start the Lens with the camera at its reset pose: the stage is placed relative to where you stand when the Lens starts.
4. Let the greeting and ghost demo play (about 18 s). Then click (pinch) the ring on the chest in a steady rhythm, about twice a second. Try going slower to see the ghost hands come back.
5. In the triage drill, click **Tap & shout**, **Check breathing**, then a choice. At the end, click **Try again**.
6. To run the automated test, open the LEAF panel and run `first_response_drill`.

## Repository

| Path | What |
|---|---|
| `First Response/` | Lens Studio project. The drill is `Assets/Scripts/FirstResponse.ts`, and the LEAF scenario is in `Assets/Tests/`. |
| `devpost/design-brief.md` | Devpost plan-lens brief (draft) with seven done criteria |
| `devpost/submission.md` | Draft submission text. Not submitted. |
| `devpost/film/` | Story brief, 150 s shot list and voiceover |
| `tools/lsmcp.py` | Small JSON-RPC client for this project's own Lens Studio MCP endpoint. It logs every call. |
| `tools/blender/` | Headless Blender scripts that build the manikin, mat and AED trainer GLBs |
| `tools/audio/` | Sound-effect synthesis, TTS fetch and audio processing scripts |
| `evidence/` | MCP call log, Preview screenshots, LEAF logs. TODO(lead): criterion map / VERIFICATION.md |
| `CREDITS.md` | Every third-party asset and its license |

## How we built it with CLAD

This section reports what actually happened. TODO(lead): fill the counts and results from the final evidence before submitting.

**Planning.** The Devpost Learn `plan-lens` skill produced [devpost/design-brief.md](devpost/design-brief.md). Saurabh authorized the agent to answer the interview on his behalf, so every choice he didn't state himself is marked as an assumption. The brief keeps seven done criteria, each checkable with the mouse in Interactive Preview.

**CLAD skills and agents (ls-clad).**
- `lens-studio-router` and its field notes: the routing and the SPECS knowledge base (InteractionKit and UI Kit usage, additive-display rules, init order).
- `scene-construction`, `materials`, `camera-and-rendering` and `lens-api` patterns: the runtime-built stage (procedural rings, ink strokes, readout, cards) and cloned unlit guide materials.
- `font-selector` and `icon-selector` through the MCP `FontSelector` and `IconSelector` tools: Atkinson Hyperlegible for legibility, and the Material `support_agent` icon for the instructor portrait.
- `build-sfx` style local synthesis: all 15 sound effects are synthesized from scratch by our own numpy script, `tools/audio/sfx_synth.py`. There are no samples.
- `specs-leaf-write-scenarios`: the `first_response_drill` LEAF scenario.
- `lens-evaluation`: TODO(lead) effort level and findings fixed.

**Lens Studio MCP.** The agent drove its own Lens Studio instance through the project's own authenticated loopback MCP endpoint (streamable-HTTP JSON-RPC). It used a small client, `tools/lsmcp.py`, which never prints the token and appends every call to [evidence/mcp-calls.log](evidence/mcp-calls.log) with the tool name, argument keys, duration and result. Tools seen in the log so far:
- `RecompileTypeScriptTool`: compile cycles.
- `RunAndCollectLogsTool`: preview refreshes and log checks.
- `CapturePanelScreenshotTool`: Preview screenshots of each state.
- `MovePreviewCamera`: the kneeling and side camera views.
- `PreviewPanelTool`: preview device and scene setup.
- `scene-graphql` and `asset-graphql`: scene and asset queries and wiring.
- `FontSelector` and `IconSelector`: the font and icon imports.

TODO(lead): final call count and date range from the log (31 calls at the time this draft was written), plus any LEAF tools such as `run_leaf_scenario`.

**LEAF.** The `first_response_drill` scenario (`First Response/Assets/Tests/FirstResponseScenario.ts`) uses LEAF's simulated hand to drive the whole drill. It asserts on:
- the TRAINING MANIKIN label and the safety line;
- the ghost hands showing during the demo and the handover within 30 s;
- the SIMULATED REMOTE INSTRUCTOR badge and caption;
- pinches counted once each, with the rate near 110 and "Good rhythm";
- *no depth claim anywhere on stage*, except the timing note;
- lock-in after five in-band compressions, with the ghost faded;
- "Faster" and the ghost returning when the rate drops, then fading again;
- the "Keep arms straight" annotation at compression 12;
- the triage drill: choices hidden until both checks are done, a wrong choice explained in place on the same case, and right-choice confirmations;
- the summary values, the finale burst, and Try again resetting the count.

TODO(lead): pass record (for example "passed N runs in a row on the final build, about X s each"), the log path, and which criteria are visual-only.

**Assets built for this project.**
- The manikin is built by a headless Blender script (`tools/blender/build_manikin.py`). It starts from an MPFB 2 / MakeHuman CC0 base body and cuts it to a torso and head. It's then voxel-remeshed into a smooth, closed manikin shell, decimated to about 32k triangles, laid supine with its origin under the compression point, and given a baked color and ambient-occlusion texture.
- The mat uses a tinted Poly Haven CC0 leather texture.
- The AED trainer case is modeled from scratch in script. It has no brand and no text.
- The ghost hands are the InteractionKit hand meshes, shown in a translucent cyan guide material.

## Design lessons credited

- **Adaptive ghost fade:** the idea that the ghost hand should fade while the learner is in step, and come back when they slip, comes from Saurabh's earlier team project **Ink and Ivory** (WebXR, github.com/shiwani42/ink-and-ivory). It also draws on *Skill-Adaptive Ghost Instructors: Enhancing Retention and Reducing Over-Reliance in VR Piano Learning* (arXiv 2603.06253, 2026), https://arxiv.org/abs/2603.06253. **Only the idea is reused.** This Lens's code is new and written for this engine.
- **Ghost hands from InteractionKit hand meshes in a ghost material:** we adapted this approach from our sibling hackathon Lens **Quarter Turn**. That Lens is our own work from this same hackathon.

## AI assistance and pre-existing work

- **AI coding agents:** Claude Code agents, using the CLAD (ls-clad) plugin and the Lens Studio MCP, wrote the Lens code, the LEAF scenario, the Blender and audio build scripts, and these docs. Saurabh directed the design, set the quality bar and reviewed the result.
- **Synthetic voice:** the instructor lines are generated with Azure OpenAI **gpt-4o-mini-tts**, voice **"coral"**. They are labeled in the Lens as a simulated instructor with a synthetic voice. The voice isn't a real person.
- **No generative 3D or images:** the manikin, mat and AED come from CC0 sources and our own Blender scripts, as listed above.
- **Pre-existing code:** none beyond the Lens Studio Spectacles template and Snap's packages (InteractionKit/SIK, UI Kit, LEAF, and the template's other bundled packages). Techniques from earlier work are credited above as ideas only.
- Development took place during the hackathon period. See the commit history. TODO(lead): confirm once the work is committed.

## Credits

See [CREDITS.md](CREDITS.md) for every asset and its license. In short:
- MakeHuman / MPFB 2 base body (CC0)
- Poly Haven leather texture (CC0)
- Atkinson Hyperlegible font (SIL OFL 1.1)
- Material Symbols `support_agent` icon (Apache 2.0)
- Synthetic voice from Azure OpenAI gpt-4o-mini-tts
- Sound effects synthesized by our own script
- Snap's Lens Studio packages
