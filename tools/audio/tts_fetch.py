"""Fetch voice lines from Azure AI Foundry gpt-4o-mini-tts as raw WAV.
Run with env from ~/.config/azure-burst/foundry.env (key never printed)."""
import json, os, sys, urllib.request, pathlib, time
HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE.parent / "out" / "audio" / "raw"
VOICE = os.environ.get("VO_VOICE", "coral")
INSTR = "Voice: a calm, encouraging first-aid course instructor, unhurried, clear diction. Warm and reassuring, gentle pace, natural pauses at full stops."
lines = json.loads((HERE / "vo_lines.json").read_text())
only = sys.argv[1:]
RAW.mkdir(parents=True, exist_ok=True)
for name, text in lines.items():
    if only and name not in only: continue
    body = json.dumps({"model": "gpt-4o-mini-tts", "voice": VOICE, "input": text,
                       "instructions": INSTR, "response_format": "wav"}).encode()
    req = urllib.request.Request(os.environ["AZURE_FOUNDRY_OPENAI_V1"] + "audio/speech", data=body,
        headers={"api-key": os.environ["AZURE_FOUNDRY_KEY"], "content-type": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                (RAW / f"{name}.wav").write_bytes(r.read())
            print("ok", name); break
        except Exception as e:
            print("retry", name, type(e).__name__, getattr(e, "code", "")); time.sleep(3 * (attempt + 1))
    else:
        print("FAILED", name)
