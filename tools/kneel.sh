#!/bin/sh
# Kneeling learner view in Preview 1: position (x y z) then pitch down by $4 degrees, yaw $5.
cd "$(dirname "$0")/.."
python3 tools/lsmcp.py call MovePreviewCamera "{\"previewName\":\"Preview 1\",\"commands\":[{\"action\":\"reset\"},{\"action\":\"setPosition\",\"target\":{\"x\":${1:-0},\"y\":${2:--50},\"z\":${3:-30}}},{\"action\":\"rotate\",\"pitch\":${4:--32},\"yaw\":${5:-0}}]}" | python3 -c "import json,sys; print(json.load(sys.stdin)['cameraPose'])"
