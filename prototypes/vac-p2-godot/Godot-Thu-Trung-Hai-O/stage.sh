#!/usr/bin/env bash
# Shared staging for the native demo and the Web export.
set -euo pipefail
project=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$project/../../.." && pwd)
stage=$1
shift
cp -R "$project/." "$stage/"
overview="$repo/prototypes/vac-low-poly"
# Share the same kitchen on the map and in the room, without shipping the art studio.
mkdir -p "$stage/art"
cp "$overview/art/KitchenSet.tscn" "$stage/art/"
cp "$project/../Godot-Hoi-Bep-Cui/asset/steam-atlas.png" "$stage/art/"
cp "$overview/art/animals/ga_ri_hen.glb" "$stage/art/"
for model in waxy_corn mustard_greens kitchen_earthen_floor kitchen_roof_frame kitchen_clay_roof clay_wood_stove \
  kitchen_prep_table kitchen_earthenware_jar kitchen_bamboo_tray kitchen_clay_pot fish_soup_bowl; do
  cp "$overview/art/$model.glb" "$stage/art/"
done
if [[ "${1:-}" == "--farm" ]]; then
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
