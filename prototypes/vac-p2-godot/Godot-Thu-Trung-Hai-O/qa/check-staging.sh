#!/usr/bin/env bash
# Exercise the existing-directory contract used by run-local.sh and build-web.sh.
set -euo pipefail

project=$(cd "$(dirname "$0")/.." && pwd)
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT

check_stage() {
  local mode=$1
  shift
  local dest="$scratch/$mode"
  mkdir "$dest"
  bash "$project/stage.sh" "$dest" "$@" || return 1
  local scene=LowPoly.tscn
  cmp "$project/../Godot-Hoi-Bep-Cui/asset/steam-atlas.png" "$dest/art/steam-atlas.png" || return 1
  for model in waxy_corn mustard_greens ga_ri_hen; do
    test -s "$dest/art/$model.glb" || return 1
  done
  test -f "$dest/art/KitchenSet.tscn" || return 1
  test -f "$dest/art/fish_soup_bowl.glb" || return 1
  test -f "$dest/art/kitchen_clay_pot.glb" || return 1
  if [[ "$mode" == farm ]]; then
    scene=farm/integration/IntegratedFarm.tscn
    cmp "$project/../Godot-Dau-Phieu-HTX/asset/stamp-atlas.png" "$dest/htx/asset/stamp-atlas.png" || return 1
    test -f "$dest/htx/MapHtx.tscn" || return 1
    test -f "$dest/web/export_presets.cfg" || return 1
  fi
  cmp "$project/asset/egg-pickup.png" "$dest/asset/egg-pickup.png" || return 1
  grep -Fxq "run/main_scene=\"res://$scene\"" "$dest/project.godot" || return 1
  test -f "$dest/$scene" || return 1
  echo "PASS staging $mode ($scene)"
}

failed=0
check_stage native || failed=1
check_stage farm --farm || failed=1
exit "$failed"
