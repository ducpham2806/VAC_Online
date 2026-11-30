#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export PYTHONDONTWRITEBYTECODE=1 HOME="$tmp/home" XDG_DATA_HOME="$tmp/data" XDG_CACHE_HOME="$tmp/cache" XDG_CONFIG_HOME="$tmp/config"
mkdir -p "$HOME" "$XDG_DATA_HOME" "$XDG_CACHE_HOME" "$XDG_CONFIG_HOME"
python3 "$here/import_preview.py" "$tmp/frames"
for f in "$here/../../Godot-CROP-N01/frames"/*.png; do cmp "$f" "$tmp/frames/$(basename "$f")"; done
cp -a "$here/../../Godot-CROP-N01" "$tmp/board"
timeout 18 godot --headless --path "$tmp/board" --import > "$tmp/import.log" 2>&1 || { cat "$tmp/import.log"; exit 1; }
for view in compact wide; do
 VAC_GATE_VIEW="$view" timeout 10 godot --headless --path "$tmp/board" --script res://qa/check.gd > "$tmp/$view.log" 2>&1 || { cat "$tmp/$view.log"; exit 1; }
 cat "$tmp/$view.log"
 grep -q 'RESULT 33/33' "$tmp/$view.log"
 ! grep -qE '(^ERROR:|^SCRIPT ERROR)' "$tmp/$view.log"
done
