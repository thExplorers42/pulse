# Credits: First Response

Every third-party asset in this project and its license. Everything not listed here was made for this project during the hackathon. TODO(lead): merge in `tools/out/CREDITS-assets.md` from the Blender asset agent when it lands, and recheck this list against the final `First Response/Assets/` folder.

## 3D models (built by our scripts in `tools/blender/`, Blender 5.2 headless)

| Asset | Source | License | Notes |
|---|---|---|---|
| Training manikin (`manikin.glb`) | [MakeHuman](http://www.makehumancommunity.org/) base mesh, generated with the [MPFB 2](https://static.makehumancommunity.org/mpfb.html) Blender extension (macro settings: gender 0.6, age 0.5, muscle 0.5, weight 0.5) | Base mesh and assets: **CC0 1.0**. MPFB is the tool only; none of its code ships in the Lens. | Our script `build_manikin.py` cuts the body to a torso and head, voxel-remeshes it into a closed manikin shell, decimates it to about 32k triangles, adds the blue shorts band, and bakes color times ambient occlusion. |
| Training mat (`mat.glb`) | Mat geometry by our script `build_mat.py`. The texture is [Poly Haven "Leather White"](https://polyhaven.com/a/leather_white) (diffuse, normal and roughness at 1k). | **CC0 1.0** | The texture is tinted teal, and roughness is packed into a glTF metal-rough map. |
| AED trainer case (`aed_trainer.glb`) | Modeled from scratch by our script `build_aed.py` | Our original work | Generic shape with no brand and no text. The "TRAINING DEVICE ONLY" label is Lens text. |
| ambientCG textures | TODO(lead): list any ambientCG CC0 material actually used, or delete this row | CC0 1.0 | |

## Ghost hands

- The InteractionKit hand meshes, from Snap's InteractionKit package, are shown in our own translucent guide material. Their use follows the Lens Studio and package license terms.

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
- Scripts are in `tools/audio/`: `tts_fetch.py`, `vo_process.py` and `vo_lines.json`. Line text and durations are in `tools/out/audio/voice-lines.json`.

**Sound effects and room tone (`sfx_*.wav`, `amb_room.wav`)**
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
- **Quarter Turn**: our sibling Lens from this hackathon. We adapted its approach of putting InteractionKit hand meshes in a ghost material.
