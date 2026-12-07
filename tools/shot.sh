#!/bin/sh
cd "$(dirname "$0")/.."
python3 tools/lsmcp.py call CapturePanelScreenshotTool "{\"pluginId\":\"Snap.Plugin.Gui.PreviewPanel\",\"previewName\":\"Preview 1\",\"maxDimension\":${2:-1400},\"outputPath\":\"$PWD/evidence/shots/$1.png\"}" >/dev/null && echo evidence/shots/$1.png
