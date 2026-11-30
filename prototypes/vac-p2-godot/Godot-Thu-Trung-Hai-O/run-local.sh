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
bash "$project/stage.sh" "$stage" "${1:-}"
if [[ "${1:-}" == "--farm" ]]; then shift; fi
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
