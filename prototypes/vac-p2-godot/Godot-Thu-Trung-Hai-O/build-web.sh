#!/usr/bin/env bash
set -euo pipefail
project=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$project/../../.." && pwd)
godot_bin="${GODOT_BIN:-godot}"
mkdir -p "$1"
output=$(cd "$1" && pwd)

stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
bash "$project/stage.sh" "$stage" --farm
sed 's|^config/name=.*|config/name="VAC · Nông trại P2"|' "$stage/project.godot" > "$stage/web-project.godot"
mv "$stage/web-project.godot" "$stage/project.godot"
cp "$project/web/P2Web.gd" "$stage/"
cp "$project/web/export_presets.cfg" "$stage/"
printf '\n[autoload]\nP2Web="*res://P2Web.gd"\n' >> "$stage/project.godot"

chapter2=false
if [[ "${VAC_P2_WORK_FIXTURE:-}" == "chapter2" ]]; then chapter2=true; fi
"$repo/node_modules/.bin/esbuild" --define:VAC_CHAPTER2_FIXTURE="$chapter2" "$project/web/preview.ts" --bundle --platform=browser \
  --format=iife --minify --outfile="$output/p2-engine.js"
"$godot_bin" --headless --path "$stage" --editor --import
"$godot_bin" --headless --path "$stage" --export-release Web "$output/index.html"
cp "$project/web/vercel.json" "$output/"
