#!/bin/zsh
# One continuous window-only take of the Lens for the film (devpost/film/edit-list.md §0).
# Caller must already hold the exclusive `record` slot. Window-only capture of OUR Lens Studio
# (pid in .ls-pid) via ScreenCaptureKit; the LEAF scenario first_response_film_take drives the input.
set -u
cd "$(dirname "$0")/.."
PID=$(cat .ls-pid)
OUT=${1:-evidence/recording/raw.mp4}
mkdir -p evidence/recording
STOP=evidence/recording/.stop; rm -f "$STOP"
LOG=evidence/recording/take.log; : > "$LOG"

python3 tools/lsmcp.py call MovePreviewCamera '{"previewName":"Preview 1","action":"reset"}' >/dev/null
tools/wincap/winrec "$PID" "$OUT" 210 "$STOP" >>"$LOG" 2>&1 &
REC=$!
sleep 2.5
echo "$(date +%T) leaf start" >>"$LOG"
python3 tools/lsmcp.py call run_leaf_scenario '{"onDevice":false,"scenarioId":"first_response_film_take"}' >evidence/recording/leaf-result.json 2>&1 &
LEAF=$!
sleep 1.6
tools/kneel.sh >>"$LOG" 2>&1
echo "$(date +%T) kneeled" >>"$LOG"
wait $LEAF
echo "$(date +%T) leaf done" >>"$LOG"
sleep 1
touch "$STOP"
wait $REC
rm -f "$STOP"
cat "$LOG"
head -c 600 evidence/recording/leaf-result.json
