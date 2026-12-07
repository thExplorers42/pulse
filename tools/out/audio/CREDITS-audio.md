# First Response: audio credits

## Voice lines (vo_*.wav)
- Text-to-speech: Azure OpenAI **gpt-4o-mini-tts** (via Azure AI Foundry), voice **"coral"**.
- Style instructions: "a calm, encouraging first-aid course instructor, unhurried, clear diction".
- Generated 2026-12-07. **Synthetic voice**, presented in the Lens as a *simulated remote instructor*; not a real person.
- Post-processing: 44.1 kHz mono 16-bit, edges trimmed to ~60 ms, -16 LUFS integrated, true peak <= -1 dBTP.
- Scripts: `tools/audio/tts_fetch.py` (fetch), `tools/audio/vo_process.py` (process), lines in `tools/audio/vo_lines.json`.
- Text and durations: `voice-lines.json`. Unprocessed 24 kHz TTS sources: `raw/` (not for import).

## Sound effects (sfx_*.wav, amb_room.wav)
- Procedurally synthesized by our own script, `tools/audio/sfx_synth.py` (numpy, no samples, no third-party audio).
- Generated 2026-12-07. License-clean; original work for this project.
- Verification: `tools/audio/verify_audio.py`.
