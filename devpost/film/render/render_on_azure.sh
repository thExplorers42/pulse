#!/usr/bin/env bash
# Render the Pulse countdown film on Azure (burst), from the raw window-only take.
#   bash devpost/film/render/render_on_azure.sh            # full render -> devpost/video/final.mp4
#   PREVIEW=1 bash devpost/film/render/render_on_azure.sh  # 480x270 ultrafast preview, same plan
# Steps: rebuild overlays (Pillow, ~30 s, niced) -> stage a bundle -> burst run (measure events, plan, ffmpeg) -> copy results.
# Nothing heavy runs on the Mac. Stops if burst reports SPEND LOCK (never unlock it yourself).
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
FILM="$REPO/devpost/film"; R="$FILM/render"; VID="$REPO/devpost/video"
RAW="${RAW:-}"   # override only for tests
[ -n "$RAW" ] || for c in "$REPO/evidence/recording/raw.mov" "$REPO/evidence/recording/raw.mp4"; do [ -f "$c" ] && RAW="$c" && break; done
[ -n "$RAW" ] || { echo "no raw take at evidence/recording/raw.mov or raw.mp4"; exit 1; }
PY="${PY:-$HOME/.cache/hackathon-demo-video/venv/bin/python}"

echo "1/4 overlays (re-read the live v2 Blender renders, brief, MCP log, LEAF log)"
nice -n 15 "$PY" "$R/build_overlays.py" "$REPO" "$R/overlays"

echo "2/4 bundle"
B="$R/_bundle"; rm -rf "$B"; mkdir -p "$B/film/render/lens_audio" "$B/film/audio"
cp "$R/film.py" "$B/film/render/"
[ -f "$R/events.override.json" ] && cp "$R/events.override.json" "$B/film/render/"
[ -f "$R/crop.txt" ] && cp "$R/crop.txt" "$B/film/render/"
cp -R "$R/overlays" "$B/film/render/overlays"
cp -R "$FILM/audio/vo" "$FILM/audio/sfx" "$FILM/audio/music" "$B/film/audio/"
rm -f "$B/film/audio/vo/take.mp3" "$B/film/audio/vo/take_alignment.json"
cp "$REPO/First Response/Assets/Audio/"*.wav "$B/film/render/lens_audio/"
find "$B" -name '._*' -delete; find "$B" -name '.DS_Store' -delete

MODE=""; [ "${PREVIEW:-0}" = "1" ] && MODE="--preview"
OUT="$R/_out"; rm -rf "$OUT"
RAWB="$(basename "$RAW")"
echo "3/4 burst (D16, TTL 45 min)"
COPYFILE_DISABLE=1 burst run -s d16 -t 45 -i "$B" -i "$RAW" -o "$OUT" -- \
  "cd \$IN/_bundle/film/render && uv run -q --with numpy python film.py measure \$IN/$RAWB --out \$OUT/events.json \
   && { [ -f events.override.json ] && cp events.override.json \$OUT/ || true; } \
   && uv run -q --with numpy python film.py render \$IN/$RAWB \$OUT --events \$OUT/events.json $MODE \
   && rm -rf \$OUT/_work"

echo "4/4 results"
mkdir -p "$VID"
if [ -z "$MODE" ] && [ "${NOCOPY:-0}" != "1" ]; then
  [ -f "$VID/final.mp4" ] && mv "$VID/final.mp4" "$VID/final_prev_$(date +%H%M).mp4"   # keep the previous cut
  cp "$OUT/final.mp4" "$OUT/final_voice_only.mp4" "$OUT/final.srt" "$OUT/thumbnail.png" "$OUT/thumbnail_1080.png" "$VID/"
fi
[ "${NOCOPY:-0}" = "1" ] || cp "$OUT/events.json" "$R/events.json"
ls -la "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"/final*.mp4
