# Credits: Pulse

Every third-party asset in this project and its license. Everything not listed here was made for this project during the hackathon. Pulse's Lens Studio project folder keeps the working name `First Response/`.

This file merges the asset agents' notes in `tools/out/CREDITS-assets.md` (v1, 2026-12-07) and `tools/out/v2/CREDITS-v2.md` (v2, 2026-12-08). The Lens ships the **v2** manikin and mat, the v1 AED trainer case and the ghost hands; triangle counts below are read from the GLBs in `First Response/Assets/Models/`.

## 3D models (built by our scripts in `tools/blender/`, Blender 5.2.3 headless)

Blender is GPL; its outputs are ours. All scripts were written fresh for this project. Techniques such as bevels, baked AO and headless MPFB were learned from Saurabh's earlier Meta VR projects; no code was copied.

| Asset | Source | License | Notes |
|---|---|---|---|
| Training manikin (`manikin.glb`, v2) | [MakeHuman](http://www.makehumancommunity.org/) base mesh, targets and system assets, generated with [MPFB 2.0.18](http://static.makehumancommunity.org/mpfb.html) (macro settings: gender 0.6, age 0.5, muscle 0.5, weight 0.5). Neutral average adult, no real person's likeness. No skin or clothes packs. | MakeHuman assets: **CC0 1.0** ([license](https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.md), verified 2026-12-07). MPFB is the tool only; none of its code ships in the Lens. | Our scripts `build_manikin_v2.py` and `fr_common.py` cut the body to a torso and head, remesh it into a closed manikin shell, add the blue shorts band, a `Compress` morph target (up to 1.8 cm, visual only) and landmark hints, and bake color times ambient occlusion. 32,536 triangles. |
| Training mat (`mat.glb`, v2) | Procedural geometry by our script `build_mat_v2.py`. Texture: [ambientCG **Fabric030**](https://ambientcg.com/view?id=Fabric030), 1K-JPG set (Color and NormalGL), downloaded 2026-12-08 from https://ambientcg.com/get?file=Fabric030_1K-JPG.zip | **CC0 1.0** ([ambientCG license](https://docs.ambientcg.com/license/)) | The color map is tinted to #8FA3B8 by our script. 3,432 triangles. |
| AED trainer case (`aed_trainer.glb`) | Modeled from scratch by our script `build_aed.py`; colors and AO baked to `tools/out/aed_trainer_basecolor.png` | Our original work | Generic shape with no brand, logo or text. The "TRAINING DEVICE ONLY" label is Lens text. 7,276 triangles. |
| Ghost hands (`ghost_hands.glb`, nodes `GhostHands` and `GhostShell`) | MakeHuman base mesh via MPFB 2, neutral adult macro, game_engine rig | MakeHuman assets: **CC0 1.0** | Our script `build_ghost_hands.py` poses the hands in an interlocked CPR grip, cuts and caps the forearms, adds an outline shell and exports. 24,000 triangles plus a 24,000-triangle shell. The Lens draws them in our own translucent guide material. |

**No longer used:** the v1 mat (`tools/out/mat.glb`, script `build_mat.py`) used Poly Haven "Leather White" by Rob Tuytel (CC0). The shipped v2 mat (`build_mat_v2.py`) uses only ambientCG Fabric030; no Poly Haven texture is in the Lens.

## Ghost-hands fallback

- If the ghost-hands prefab is not set, the Lens code falls back to the InteractionKit hand meshes from Snap's InteractionKit package, drawn in our own guide material (`FirstResponse.ts`). Their use follows the Lens Studio and package license terms. The shipped Lens uses the MPFB ghost hands above.

## Fonts and icons

| Asset | Source | License |
|---|---|---|
| Atkinson Hyperlegible (`Assets/Fonts/Atkinson Hyperlegible.ttf`) | Braille Institute of America, via Google Fonts, imported with the CLAD `FontSelector` tool | [SIL Open Font License 1.1](https://openfontlicense.org/) |
| `support_agent` icon (`Assets/Icons/support_agent.png`) | [Google Material Symbols](https://fonts.google.com/icons), imported with the CLAD `IconSelector` tool | [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0) |

## Audio

**Voice lines (`vo_*.wav`, 11 lines)**
- Text-to-speech from Azure OpenAI **gpt-4o-mini-tts**, via Azure AI Foundry, voice **"coral"**.
- Style prompt: "a calm, encouraging first-aid course instructor, unhurried, clear diction".
- Generated 2026-12-07.
- This is a **synthetic voice**. The Lens presents it as a *simulated remote instructor* ("scripted · synthetic voice"). It is not a real person.
- Post-processing: 44.1 kHz mono 16-bit, edges trimmed to about 60 ms, −16 LUFS integrated, true peak at or below −1 dBTP.
- Scripts are in `tools/audio/`: `tts_fetch.py`, `vo_process.py` and `vo_lines.json`. Line text and durations are in `tools/out/audio/voice-lines.json`. Unprocessed 24 kHz TTS sources are in `tools/out/audio/raw/` and are not imported.

**Sound effects and room tone (`sfx_*.wav`, `amb_room.wav`, 15 files)**
- Synthesized procedurally by our own script, `tools/audio/sfx_synth.py` (numpy). It uses no samples and no third-party audio.
- These are original work for this project, generated 2026-12-07, and are license-clean.
- They are verified by `tools/audio/verify_audio.py`.

There is no music.

## Lens Studio template and packages

These come from Snap's Lens Studio 5.25.1 Spectacles template and Asset Library and are used under Snap's terms:
- InteractionKit (SIK)
- UI Kit
- LEAF
- Motion
- Icons
- Bitmoji 3D
- the template's render target, device camera texture and environment map (`Echopark.hdr`). TODO(lead): confirm the HDR came with the template.

We didn't modify any package code.

## Medical guidance referenced (not reproduced)

- American Heart Association, *Highlights of the 2020 AHA Guidelines for CPR and ECC*: https://cpr.heart.org/-/media/CPR-Files/CPR-Guidelines-Files/Highlights/Hghlghts_2020_ECC_Guidelines_English.pdf
- Panchal et al., *Part 3: Adult Basic and Advanced Life Support*, Circulation 2020: https://doi.org/10.1161/CIR.0000000000000916
- Olasveengen et al., *European Resuscitation Council Guidelines 2021: Basic Life Support*, Resuscitation 161 (2021) 98–114: https://doi.org/10.1016/j.resuscitation.2021.02.009

## Ideas credited (no code reused)

- **Ink and Ivory**: Saurabh's earlier team project (github.com/shiwani42/ink-and-ivory), the source of the adaptive ghost-hand fade idea.
- *Skill-Adaptive Ghost Instructors* (arXiv 2603.06253): https://arxiv.org/abs/2603.06253
- **Quarter Turn**: our sibling Lens from this hackathon. We adapted its approach of putting InteractionKit hand meshes in a ghost material; in Pulse that path is now only the code fallback.


## Film imagery

- Opening stills of the bystander (`devpost/film/render/stills/s1.jpg`, `s2.jpg`): AI-generated with FLUX.2-pro on Azure AI Foundry for this film. Fictional person; disclosed in the YouTube description.
- Card design follows Saurabh's own Skills Atlas `surface` exhibit (instrument / scope-strip look).
