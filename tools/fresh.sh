#!/bin/sh
# Restart the lens with the Preview 1 camera at the standing start pose, then kneel beside the manikin.
cd "$(dirname "$0")/.."
python3 tools/lsmcp.py call MovePreviewCamera '{"previewName":"Preview 1","action":"reset"}' >/dev/null
python3 tools/lsmcp.py call PreviewPanelTool '{"action":"refresh","index":0,"waitForReady":true}' >/dev/null
python3 tools/lsmcp.py call MovePreviewCamera '{"previewName":"Preview 1","action":"reset"}' >/dev/null
sleep 3
python3 tools/lsmcp.py call RunAndCollectLogsTool '{"mode":"tail","previewName":"Preview 1"}' | python3 -c "import json,sys; d=json.load(sys.stdin); print([p[-110:] for p in d.get('prints',[]) if 'First' in p or 'rror' in p][-1:])"
[ "$1" = "stand" ] || tools/kneel.sh
