# YouTube upload: Pulse demo film

**Status:** not uploaded. The coordinator uploads after Saurabh says yes.

**File:** `devpost/video/final.mp4`, 2:43, 1080p30 (recut v2; v1 kept as `final_v1.mp4`). A voice-only alternative (no music or heartbeat) is in `final_voice_only.mp4`. Captions: `final.srt`.

## Title

```
Pulse: your hands, guided through the first two minutes of CPR practice
```

Shorter alternative, if a 60-character cap matters: `Pulse: Your hands, guided (Spectacles Lens demo)`.

## Description

```
Pulse puts life-size ghost hands on a training manikin, right where yours go. They show you once, pressing in time with a glowing 110-a-minute ring, then let go. You pinch in rhythm and the ring turns gold. Drift, and the hands come back to pace you. Then a quick triage drill with three simulated casualties, a summary, and Try again.

Most of us took a first-aid course once, years ago, and forgot how fast and where. A phone video shows someone else's hands, and you can't hold a phone with your hands on a chest. On Spectacles the guidance sits on the exact spot, at real scale, and both hands stay free.

The film is one continuous, real-time recording of the Lens running in Lens Studio's Interactive Preview, followed by how it was built: a plan-lens design brief, CLAD building it through the Lens Studio MCP, the hands and manikin made in Blender, and a LEAF scenario that runs the whole drill.

Code and write-up: https://github.com/thExplorers42/pulse
Team: Saurabh Gupta, Shiwani Mishra

What's real and what isn't:
- Training simulation, not medical advice. It doesn't teach or certify CPR. In a real emergency, call your local emergency number.
- Only timing is read. Each pinch counts as one compression, and no depth is measured. In Preview, mouse clicks stand in for pinches.
- The "remote instructor" is simulated: scripted lines and pre-drawn marks, with no live person and no AI at runtime. The triage casualties and their states are simulated too.
- Pulse was built with AI coding agents (Claude Code driving CLAD through the Lens Studio MCP), directed by the team.
- The voices are synthetic. The narrator is ElevenLabs ("Brian"), and the in-Lens instructor is Azure OpenAI gpt-4o-mini-tts ("coral").
- The music pulse, heartbeat and sound effects are synthesised in code. There's no third-party music.
- The opening (a stranger collapsing, a bystander who freezes) uses two AI-generated still images (FLUX.2-pro on Azure AI Foundry) of a fictional person, slowly pushed in. They are illustrations, not a real incident and not footage of the Lens.
- Statistics: about 350,000 US out-of-hospital cardiac arrests a year; fewer than half get CPR from someone nearby; immediate CPR can double or triple survival. Source: American Heart Association (newsroom.heart.org CPR facts 2025; heart.org, Oct 2026, "Learn CPR: why it matters").
- The vision section replays the ghost-hands demo from the same take in slow motion (1/3.4 speed).
- 3D assets: the manikin and hands come from MakeHuman/MPFB (CC0), the mat texture from ambientCG Fabric030 (CC0). Full credits are in CREDITS.md in the repo.
- Editing: the opening is 13 seconds of AI-generated stills. After that, the Lens footage plays uncut at real speed, with narration and music on top and a few Lens lines ducked under the narrator.

Chapters
0:00 A stranger collapses
0:26 The hands show you once
0:35 Your hands: rhythm, drift, re-lock
0:58 Triage drill (simulated)
1:45 Try again: the second round
2:07 The vision
2:24 Built with CLAD
```

**Chapter times are measured** from the real take (`devpost/film/render/events.json`, film time F = L + 13). To recompute after a new take:
- "The hands show you once" = `watch1` + 13;
- "Your hands" = `yourturn1` + 13;
- "Triage" = `triage1` + 13;
- "Try again" = `watch2` + 13;
- "Built with CLAD" = 2:02 (fixed).

YouTube needs each chapter to be at least 10 s long, with the first at 0:00.

## Tags

Pulse, Spectacles, Snap Spectacles, Lens Studio, CLAD, Lens Studio MCP, AR, CPR training, first aid drill, ghost hands, LEAF, Claude Code, hackathon

## Thumbnail plan

- **Frame:** the hero moment, with the translucent interlocked ghost hands pressing on the manikin's chest inside the glowing ring. `film.py` grabs it automatically 3.5 s after the demo starts (`THUMB_AFTER_DEMO` changes the offset).
- **Text:** the left 900 px gets a dark panel with **Pulse** (white), **Your hands, guided.** (gold) and "the first two minutes, practised on a manikin" (`render/overlays/thumb_text.png`).
- **Output:** `devpost/video/thumbnail.png` (1280×720, for YouTube) and `thumbnail_1080.png`.
- **Check:** the hands must sit right of the text panel and be clearly visible. If they're mid-lift, re-run with `THUMB_AFTER_DEMO=2.5`. It's a real Preview frame, not a render, as the winners' pattern advises.

## Before uploading (checklist for the coordinator)

- [ ] Saurabh has watched `final.mp4` once with sound and said yes, or picked the voice-only version.
- [ ] Chapter times updated from the plan.
- [ ] `devpost/film/AUDIT.md` written: real event times, the summary numbers from the take, and these disclosures.
- [ ] Visibility as Saurabh chooses. Not "made for kids".
