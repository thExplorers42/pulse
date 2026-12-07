#!/bin/sh
# Save via CLAD's editor-api save-project-safe.ts (run by path through ExecuteEditorCode).
cd "$(dirname "$0")/.."
python3 tools/lsmcp.py call ExecuteEditorCode "{\"path\":\"$HOME/claude-accounts/yog/plugins/cache/ls-extensions/ls-clad/1.1.0/skills/editor-api/scripts/save-project-safe.ts\"}"
