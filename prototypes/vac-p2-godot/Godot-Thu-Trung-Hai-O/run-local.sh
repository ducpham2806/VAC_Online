#!/usr/bin/env bash
set -euo pipefail
project=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$project/../../.." && pwd)
cd "$repo"
export VAC_P2_EGGS_PORT="${VAC_P2_EGGS_PORT:-8800}"
godot_bin="${GODOT_BIN:-godot}"

# Keep Godot's import cache outside the checkout.
stage=$(mktemp -d)
server=""
cleanup() {
  if [ -n "$server" ]; then
    kill "$server" 2>/dev/null || true
    wait "$server" 2>/dev/null || true
  fi
  rm -rf "$stage"
}
trap cleanup EXIT
cp -R "$project/" "$stage/"
if [[ "${1:-}" == "--farm" ]]; then
  shift
  overview="$repo/prototypes/vac-low-poly"
  mkdir -p "$stage/farm"
  cp "$overview/farm.gd" "$overview/farm.tscn" "$stage/farm/"
  cp -R "$overview/integration" "$stage/farm/"
  htx="$project/../Godot-Dau-Phieu-HTX"
  mkdir -p "$stage/htx"
  cp "$htx/Preview.gd" "$htx/Live.gd" "$htx/MapHtx.gd" "$htx/MapHtx.tscn" "$stage/htx/"
  cp -R "$htx/asset" "$htx/fixtures" "$stage/htx/"
  sed 's|^run/main_scene=.*|run/main_scene="res://farm/integration/IntegratedFarm.tscn"|' \
    "$stage/project.godot" > "$stage/farm-project.godot"
  mv "$stage/farm-project.godot" "$stage/project.godot"
fi
node --import tsx "$project/qa/local-eggs.ts" &
server=$!
for _ in $(seq 1 30); do
  kill -0 "$server"
  if curl -fsS "http://127.0.0.1:$VAC_P2_EGGS_PORT/coop" >/dev/null 2>&1; then
    break
  fi
  sleep .2
done
curl -fsS "http://127.0.0.1:$VAC_P2_EGGS_PORT/coop" >/dev/null
"$godot_bin" --headless --path "$stage" --editor --import
"$godot_bin" --path "$stage" "$@"
