#!/usr/bin/env bash
set -euo pipefail
project=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$project/../../.." && pwd)
cd "$repo"
export VAC_P2_HTX_PORT="${VAC_P2_HTX_PORT:-8799}"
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
node --import tsx "$project/qa/local-htx.ts" &
server=$!
for _ in $(seq 1 30); do
  kill -0 "$server"
  if curl -fsS "http://127.0.0.1:$VAC_P2_HTX_PORT/board" >/dev/null 2>&1; then
    break
  fi
  sleep .2
done
curl -fsS "http://127.0.0.1:$VAC_P2_HTX_PORT/board" >/dev/null
"$godot_bin" --headless --path "$stage" --editor --import
"$godot_bin" --path "$stage" "$@"
