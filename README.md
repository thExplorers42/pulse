<img src="assets/icon.svg" width="64" height="64" alt="">

# Pulse

**Your hands, guided.**

When you have to start CPR and your course was years ago, Pulse puts an instructor's ghost hands on the training manikin in front of you, presses with you at 110 per minute, then lets go when the rhythm is yours.

[![Pulse: ghost hands on the training manikin's breastbone](evidence/hero.png)](TODO-lead-youtube-link)
<!-- TODO(lead): replace the link above with the YouTube URL. -->

**[Watch the film (2:43)](TODO-lead-youtube-link)** · **[Devpost](TODO-lead-devpost-link)** · **[Repo](https://github.com/thExplorers42/pulse)**

**Mission: expert hands for any bystander, anywhere, in the minutes that decide a life.** When someone collapses, the person beside them is rarely trained, and they have about two minutes. Pulse is a first, honest step: a rhythm and triage drill on a training manikin, so your hands already know what to do. It is a training simulator, not a medical device.

Planned with plan-lens, built by CLAD through the Lens Studio MCP, tested with LEAF.

[For judges](#for-judges) · [What it does](#what-it-does) · [Real vs simulated](#what-is-real-and-what-is-simulated) · [Run it](#run-it) · [How we built it](#how-we-built-it-with-clad) · [Credits](#credits)

**Team:** Saurabh Gupta, Shiwani Mishra

> **Training simulation · not medical advice · call your local emergency number.**
> This Lens is a drill and rhythm trainer. It does not measure compression depth, does not certify anyone, and does not replace a certified first-aid or CPR course.

> Status: built and verified in Lens Studio 5.25.1 Interactive Preview. It hasn't been tested on Spectacles hardware.

> **Name note:** the product is **Pulse**. The Lens Studio project folder (`First Response/`) and the in-Lens title card still say "First Response", the working name; the folder is kept as is for history and so project paths don't break.

## For judges

| Criterion | What to look at | Where | Time |
|---|---|---|---|
| Presentation | The film: the handover, your turn, the ghost coming back, triage, summary | [Film](TODO-lead-youtube-link) | 2:43 |
| Design | The full drill, step by step, and who it's for | [What it does](#what-it-does), [Who it's for](#who-its-for), [Designing for the glasses](#designing-for-the-glasses) | 3 min |
| Innovation | Ghost hands that fade while you hold the rhythm and come back when you drift | [What it does](#what-it-does) step 6, [Design lessons](#design-lessons-credited) | 1 min |
| Technical | plan-lens brief, CLAD via the Lens Studio MCP (296 logged calls), the LEAF scenario and its runs | [How we built it](#how-we-built-it-with-clad), [design brief](devpost/design-brief.md), [MCP log](evidence/mcp-calls.log), [LEAF logs](evidence/leaf/) | 3 min |
| Honesty | What is real, what is simulated, what is untested | [Real vs simulated](#what-is-real-and-what-is-simulated) | 1 min |
| Run it yourself | Lens Studio 5.25.1, Interactive Preview, kneeling camera | [Run it](#run-it) | 5 min |

**In numbers (measured, not estimated):**
- LEAF `first_response_drill`: **3/3 consecutive passes on the final build** (runs 16–18, 57.0–58.2 s each; [log](evidence/leaf/runs-16-18.log)).
- **296** Lens Studio MCP calls logged in [evidence/mcp-calls.log](evidence/mcp-calls.log) (2026-12-07 23:15 to 2026-12-08 00:24), including 13 `run_leaf_scenario` calls.
- Manikin **32,536** triangles, ghost hands **24,000** + a **24,000**-triangle glow shell, AED trainer case **7,276**, mat **3,432** (counted from the GLBs in `First Response/Assets/Models/`).
- **11** synthetic-voice instructor lines, **15** synthesized sound effects (14 effects plus room tone), no samples.

## What it does

1. **Arrival:** a training mat and a real-scale manikin grow in on the floor about 85 cm ahead of you (the Lens looks for the floor with World Query and assumes a 170 cm eye height if it can't find it). The manikin is tagged **TRAINING MANIKIN**, a generic AED trainer case beside it reads **TRAINING DEVICE ONLY**, and a safety line is printed along the near edge of the mat: *Training simulation · not medical advice · call your local emergency number*. It stays visible the whole time.
2. **Title:** a card names the drill (*First Response · CPR rhythm & triage drill*, the working name) and gives one instruction: *Kneel beside the manikin*.
3. **Simulated instructor greeting:** a small badge floats above the manikin's head. It shows a portrait icon, the label **SIMULATED REMOTE INSTRUCTOR** and the note *scripted · synthetic voice*. A pink ring pulses while it speaks, and every line is captioned.
4. **Ghost-hands demo (the signature moment):** two translucent cyan hands, interlocked in a CPR grip, settle onto the lower half of the breastbone. A pink circle and an arrow are drawn on the spot, a metronome ring pulses at 110 beats per minute, and the hands press six times in time with it. Then they lift, fade, and the readout says **Your hands now**. This happens about 10 to 18 s after the Lens opens.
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

The Lens uses no camera, recognition, microphone, network or AI at runtime, and keeps all state in the session.

## Who it's for

- People who took a first-aid course years ago and no longer trust their sense of the rhythm.
- People who once stood frozen at an emergency and want to be the one who knows what to do next time.
- Course instructors and community groups who want learners to get more repetitions between rare, hands-on classes.

It is a practice aid for the rhythm and the first decisions. It is not a course and not a certificate.

## Why glasses

- **It draws in the world at real size.** The hand position, the rhythm ring and the instructor's marks sit on the manikin's chest, at the exact spot where your hands go. A phone video shows hands on *someone else's* manikin.
- **It leaves your body free.** Both hands stay on the manikin, and your eyes stay on the chest. You can't hold a phone or look away at a screen while you compress. Here the rhythm feedback is where you are already looking, and the instructor's voice comes to you.

## Designing for the glasses

- **Narrow field of view (about 32°×37°).** You kneel and look down at a chest about 85 cm away, so the chest, ring, readout and instructor badge all had to fit in one glance. The readout sits just beyond the chest and the badge just above the head, tilted toward eyes that are looking down. We placed them using Preview screenshots from a kneeling camera.
- **Additive display (black is transparent).** Every guide, label, panel and the ghost hands are built from light, bright colours and bright edges, never dark fills. The ghost hands carry an additive glow shell so their outline reads on both the manikin and the floor.
- **Hands free.** All guidance is in the world on the manikin and in the instructor's voice. Nothing asks you to hold or look at a separate screen.

## What is real and what is simulated

| Part | In this Lens | What a real version would use |
|---|---|---|
| Compressions | **Simulated.** Each pinch on the chest target counts as one compression, and the rate comes from the time between pinches. **No depth, recoil or hand position is measured, and none is claimed.** | Hand tracking on a real manikin, or a manikin with its own sensors |
| Manikin, mat, AED case | **Virtual**, labeled TRAINING MANIKIN and TRAINING DEVICE ONLY. The AED is a set-dressing prop; there's no AED step. The chest dips with each press as a visual cue only. | A real CPR training manikin on the floor |
| Remote instructor | **Scripted.** Pre-written lines, pre-generated synthetic voice (Azure OpenAI TTS), pre-drawn annotations. There's no live link, no real person and no AI at runtime. The badge says SIMULATED REMOTE INSTRUCTOR. | A live instructor on a second device, for example via Connected Lenses |
| Casualty states | **Simulated** values written on the triage cards. Nothing is sensed. The card header says SIMULATED STATES. | Instructor-set scenarios |
| Floor placement | Real World Query hit test when available; otherwise an assumed eye height. Preview gave no floor hit, so Preview uses the assumed floor. | Same |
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
| `First Response/` | Lens Studio project (working name, kept for history). The drill is `Assets/Scripts/FirstResponse.ts`, and the LEAF scenario is in `Assets/Tests/`. |
| `devpost/design-brief.md` | plan-lens design brief with seven done criteria |
| `devpost/WRITEUP.md` | Devpost write-up |
| `devpost/submission.md` | Devpost form fields. Not submitted yet. |
| `devpost/gallery.md` | Gallery shot list and captions |
| `devpost/film/` | Story brief, shot list and voiceover |
| `tools/lsmcp.py` | Small JSON-RPC client for this project's own Lens Studio MCP endpoint. It logs every call. |
| `tools/blender/` | Headless Blender scripts that build the manikin, mat, AED trainer and ghost-hands GLBs |
| `tools/audio/` | Sound-effect synthesis, TTS fetch and audio processing scripts |
| `evidence/` | MCP call log, Preview screenshots, LEAF logs |
| `CREDITS.md` | Every third-party asset and its license |

## How we built it with CLAD

**Pipeline:** plan-lens → `devpost/design-brief.md` → CLAD via the Lens Studio MCP → LEAF.

**Planning.** The Devpost Learn `plan-lens` skill produced [devpost/design-brief.md](devpost/design-brief.md). Saurabh authorized the agent to answer the interview on his behalf, so every choice he didn't state himself is marked as an assumption. The brief keeps seven done criteria, each checkable with the mouse in Interactive Preview.

**CLAD skills and agents (ls-clad).**
- `lens-studio-router` and its field notes: the routing and the SPECS knowledge base (InteractionKit and UI Kit usage, additive-display rules, init order).
- `scene-construction`, `materials`, `camera-and-rendering` and `lens-api` patterns: the runtime-built stage (procedural rings, ink strokes, readout, cards) and cloned unlit guide materials.
- `font-selector` and `icon-selector` through the MCP `FontSelector` and `IconSelector` tools: Atkinson Hyperlegible for legibility, and the Material `support_agent` icon for the instructor portrait.
- `build-sfx` style local synthesis: all 15 sound effects are synthesized from scratch by our own numpy script, `tools/audio/sfx_synth.py`. There are no samples.
- `specs-leaf-write-scenarios`: the `first_response_drill` LEAF scenario.
- `lens-evaluation` (medium, CLAD): ran but **unscored**. Its preview capture showed only the floor (the evaluation camera pose didn't match the floor the Lens placed; cause unresolved), so both judges withheld scores. Files: `First Response/evaluation_summary.json`, `First Response/evaluation_improvements.md`.

**Lens Studio MCP.** The agent drove its own Lens Studio instance through the project's own authenticated loopback MCP endpoint (streamable-HTTP JSON-RPC). It used a small client, `tools/lsmcp.py`, which never prints the token and appends every call to [evidence/mcp-calls.log](evidence/mcp-calls.log) with the tool name, argument keys, duration and result. The log holds **296 calls** from 2026-12-07 23:15 to 2026-12-08 00:24:

| Tool | Calls | Used for |
|---|---|---|
| `CapturePanelScreenshotTool` | 105 | Preview screenshots of each state |
| `MovePreviewCamera` | 64 | the kneeling and side camera views |
| `asset-graphql` | 24 | asset queries and wiring |
| `PreviewPanelTool` | 22 | preview device and scene setup |
| `RunAndCollectLogsTool` | 19 | preview refreshes and log checks |
| `scene-graphql` | 15 | scene queries and wiring |
| `run_leaf_scenario`, `leaf_status`, `list_leaf_scenarios` | 13, 2, 1 | LEAF runs |
| `RecompileTypeScriptTool` | 12 | compile cycles |
| `GetBoundingBox`, `CaptureRuntimeViewTool`, `QueryRuntimeSceneTool`, `ExecuteEditorCode` | 5, 5, 4, 3 | placement checks and editor edits |
| `FontSelector`, `IconSelector` | 1, 1 | the font and icon imports |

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

**Result:** 3/3 consecutive passes on the final build (runs 16–18, 57.0–58.2 s each). Logs are in [evidence/leaf/](evidence/leaf/runs-16-18.log). The film take itself was driven by a second scenario, `first_response_film_take`, and recorded window-only.

**Assets built for this project** (headless Blender 5.2.3 scripts in `tools/blender/`):
- **Manikin** (`build_manikin_v2.py`): starts from an MPFB 2 / MakeHuman CC0 base body, cut to a torso and head, voxel-remeshed into a smooth closed shell, laid supine with its origin under the compression point, with a baked color and ambient-occlusion texture. **32,536 triangles**, with a `Compress` morph target so the chest dips up to 1.8 cm with each press (visual only).
- **Mat** (`build_mat_v2.py`): our own procedural geometry, **3,432 triangles**, with the ambientCG **Fabric030** CC0 fabric texture tinted blue-grey. (The first version used a Poly Haven leather texture; it is no longer used.)
- **AED trainer case** (`build_aed.py`): modeled from scratch in script, **7,276 triangles**, no brand and no text.
- **Ghost hands** (`build_ghost_hands.py`): MPFB 2 / MakeHuman CC0 hands, posed in an interlocked CPR grip with the forearms cut and capped, **24,000 triangles**, plus a 24,000-triangle outline shell for the glowing edge. They are drawn in a translucent cyan guide material. The InteractionKit hand meshes remain only as a code fallback if the ghost-hands prefab is missing.

## Design lessons credited

- **Adaptive ghost fade:** the idea that the ghost hand should fade while the learner is in step, and come back when they slip, comes from Saurabh's earlier team project **Ink and Ivory** (WebXR, github.com/shiwani42/ink-and-ivory). It also draws on *Skill-Adaptive Ghost Instructors: Enhancing Retention and Reducing Over-Reliance in VR Piano Learning* (arXiv 2603.06253, 2026), https://arxiv.org/abs/2603.06253. **Only the idea is reused.** This Lens's code is new and written for this engine.
- **Ghost hands in a ghost material:** our first version put InteractionKit hand meshes in a ghost material, an approach adapted from our sibling hackathon Lens **Quarter Turn** (our own work from this same hackathon). That path remains as the code fallback.

## AI assistance and pre-existing work

- **AI coding agents:** Claude Code agents, using the CLAD (ls-clad) plugin and the Lens Studio MCP, wrote the Lens code, the LEAF scenario, the Blender and audio build scripts, and these docs. Saurabh directed the design, set the quality bar and reviewed the result.
- **Synthetic voice:** the 11 instructor lines are generated with Azure OpenAI **gpt-4o-mini-tts**, voice **"coral"**. They are labeled in the Lens as a simulated instructor with a synthetic voice. The voice isn't a real person.
- **No generative 3D or images:** the manikin, mat, AED and ghost hands come from CC0 sources and our own Blender scripts, as listed above.
- **Pre-existing code:** none beyond the Lens Studio Spectacles template and Snap's packages (InteractionKit/SIK, UI Kit, LEAF, and the template's other bundled packages). Techniques from earlier work are credited above as ideas only.
- Development took place during the hackathon period. See the commit history. TODO(lead): confirm once the work is committed.

## Credits

See [CREDITS.md](CREDITS.md) for every asset and its license. In short:
- MakeHuman / MPFB 2 base body, for the manikin and the ghost hands (CC0)
- ambientCG Fabric030 fabric texture, for the mat (CC0)
- Atkinson Hyperlegible font (SIL OFL 1.1)
- Material Symbols `support_agent` icon (Apache 2.0)
- Synthetic voice from Azure OpenAI gpt-4o-mini-tts
- Sound effects synthesized by our own script
- Snap's Lens Studio packages

## Built with

`clad` · `lens-studio` · `lens-studio-mcp` · `specs` · `spectacles-interaction-kit` · `spectacles-ui-kit` · `leaf` · `world-query` · `typescript` · `claude-code` · `blender` · `mpfb` · `makehuman` · `ambientcg` · `azure-openai-tts` · `python` · `numpy`
