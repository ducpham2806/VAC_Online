#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
ref=0677cb5b7d5e4f89868773532be8ba7dd143ff2c
repo=$(git -C "${1:?usage: bash replay.sh PATH_TO_VAC_GIT_OBJECTS}" rev-parse --show-toplevel)
test "$(git -C "$repo" rev-parse "$ref^{tree}")" = 87ca25d5c2906937d9e58d79db2e72a6cc3715f9
t="$(mktemp -d)"
trap 'rm -rf -- "$t"' EXIT
mkdir -p "$t/game" "$t/user" "$t/config" "$t/cache"
export XDG_DATA_HOME="$t/user" XDG_CONFIG_HOME="$t/config" XDG_CACHE_HOME="$t/cache"
git -C "$repo" archive "$ref:godot" | tar -x -C "$t/game"
cp "$here/../compare_crop_n01_estate_binding.gd" "$t/game/compare_estate_binding.gd"
for stage in 0 1 2 3; do
 actual="$(git -C "$repo" hash-object "$here/fixtures/before/$stage.png")"
 expected="$(git -C "$repo" rev-parse "$ref:art/source/wave1/CROP_N01/$stage.png")"
 test "$actual" = "$expected"
done
g=${GODOT_BIN:-godot}
"$g" --headless --path "$t/game" --editor --import --quit > "$t/import.log" 2>&1 || { cat "$t/import.log"; exit 2; }
export VAC_COMPARE_FIXTURES="$here/fixtures"
for l in wide compact; do
 for mode in positive keep_old_mature shift_draft; do
   c=""; [ "$mode" = positive ] || c="$mode"
   rc=0; env VAC_COMPARE_LAYOUT="$l" VAC_COMPARE_CONTROL="$c" timeout 15s "$g" --headless --path "$t/game" --script res://compare_estate_binding.gd > "$t/probe.log" 2>&1 || rc=$?
   cat "$t/probe.log"
   case "$mode" in positive) expected=37; expected_status=0;; keep_old_mature) expected=36; expected_status=1;; shift_draft) expected=33; expected_status=1;; esac
   test "$rc" -eq "$expected_status"
   grep -qx "ESTATE_BINDING $l $expected/37" "$t/probe.log"
 done
done
