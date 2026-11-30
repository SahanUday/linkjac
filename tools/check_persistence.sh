#!/usr/bin/env bash
# Saves through /api/ of the served app, restarts the binary, and reads the data back with the same token.
# Why the REST path and not a function endpoint: that is how a client reaches the data, and it also proves
# that accounts, API tokens, per-caller roots and the transport plugin survive a restart together.
# Needs: neojac, curl, capped. Uses a throwaway data directory and port 8301.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
port="${PERSISTENCE_PORT:-8301}"
work="$(mktemp -d)"
server_pid=""
trap '[ -n "$server_pid" ] && kill -- "-$server_pid" 2>/dev/null || true; rm -rf "$work"' EXIT

source "$root/tools/served_port.sh"
build_port "$root" "$work/build.log" capped --mem 4G --

export LD_SUPERUSER_NAME=keeper LD_SUPERUSER_PASSWORD=keeper-pass
start() { start_port "$work/data" "$port" "$work/server.log" || exit 1; }
stop() { kill -- "-$server_pid"; wait "$server_pid" 2>/dev/null || true; server_pid=""; }
api() { curl -s -X "$1" "$port_url/api/$2" -H "Authorization: Token $token" -H 'Content-Type: application/json' ${3:+-d "$3"}; }
expect() { # name, actual, wanted
  if [ "$2" = "$3" ]; then echo "ok   $1"; else echo "FAIL $1: got $2, wanted $3"; failed=1; fi
}
failed=0

start
token="$(api_token keeper keeper-pass persistence)"
[ -n "$token" ] || { echo "FAIL could not make a token"; exit 1; }
api POST bookmarks/ '{"url":"https://keep.example/a","title":"Kept","tag_names":["alpha","beta"]}' > /dev/null
api POST tags/ '{"name":"loose"}' > /dev/null
expect "before restart: one bookmark" "$(api GET 'bookmarks/?q=%23alpha' | sed -n 's/.*"count": *\([0-9]*\).*/\1/p')" 1
stop

start
expect "after restart: bookmark found by tag" "$(api GET 'bookmarks/?q=%23alpha' | sed -n 's/.*"count": *\([0-9]*\).*/\1/p')" 1
expect "after restart: title kept" "$(api GET 'bookmarks/?q=keep.example' | sed -n 's/.*"title": *"\([^"]*\)".*/\1/p')" Kept
expect "after restart: tags kept" "$(api GET 'tags/' | sed -n 's/.*"count": *\([0-9]*\).*/\1/p')" 3
expect "after restart: next id goes on" "$(api POST bookmarks/ '{"url":"https://keep.example/b"}' | sed -n 's/^{"id": *\([0-9]*\).*/\1/p')" 2
stop

exit "$failed"
