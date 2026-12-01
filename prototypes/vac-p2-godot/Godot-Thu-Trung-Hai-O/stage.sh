#!/usr/bin/env bash
# Shared staging for the native demo and the Web export.
set -euo pipefail
project=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$project/../../.." && pwd)
stage=$1
shift
cp -R "$project/." "$stage/"
if [[ "${1:-}" == "--farm" ]]; then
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
