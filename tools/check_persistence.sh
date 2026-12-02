#!/usr/bin/env bash
# Saves through /api/ of the served app, restarts the binary, and reads the data back with the same token.
# Why the REST path and not a function endpoint: that is how a client reaches the data, and it also proves
# that accounts, API tokens, per-caller roots and the transport plugin survive a restart together.
# It also keeps a favicon and a page snapshot (kept as File) and reads their bytes again after the restart.
# Needs: neojac, curl, capped, python3. Uses a throwaway data directory, port 8301 and the fixture site on 9102.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
port="${PERSISTENCE_PORT:-8301}"
work="$(mktemp -d)"
server_pid=""
fixture_pid=""
trap '[ -n "$server_pid" ] && kill -- "-$server_pid" 2>/dev/null || true; [ -n "$fixture_pid" ] && kill -- "-$fixture_pid" 2>/dev/null || true; rm -rf "$work"' EXIT

source "$root/tools/served_port.sh"
build_port "$root" "$work/build.log" capped --mem 4G --

setsid python3 "$root/parity/fixture_server.py" 9102 > /dev/null 2>&1 &
fixture_pid=$!
fixture="http://127.0.0.1:9102"
wait_for "$fixture/__seen"
export LD_SUPERUSER_NAME=keeper LD_SUPERUSER_PASSWORD=keeper-pass LD_ALLOWED_INTERNAL_HOSTS=127.0.0.1
export LD_FAVICON_PROVIDER="$fixture/favicon/{domain}" LD_ENABLE_SNAPSHOTS=True
start() { start_port "$work/data" "$port" "$work/server.log" || exit 1; }
stop() { kill -- "-$server_pid"; wait "$server_pid" 2>/dev/null || true; server_pid=""; }
api() { curl -s -X "$1" "$port_url/api/$2" -H "Authorization: Token $token" -H 'Content-Type: application/json' ${3:+-d "$3"}; }
expect() { # name, actual, wanted
  if [ "$2" = "$3" ]; then echo "ok   $1"; else echo "FAIL $1: got $2, wanted $3"; failed=1; fi
}
failed=0
checksum() { sha256sum | cut -d' ' -f1; }
field() { sed -n "s/.*\"$1\": *\"\([^\"]*\)\".*/\1/p"; } # the first string value of a key in a JSON line

start
token="$(api_token keeper keeper-pass persistence)"
[ -n "$token" ] || { echo "FAIL could not make a token"; exit 1; }
api POST bookmarks/ '{"url":"https://keep.example/a","title":"Kept","tag_names":["alpha","beta"]}' > /dev/null
api POST tags/ '{"name":"loose"}' > /dev/null
expect "before restart: one bookmark" "$(api GET 'bookmarks/?q=%23alpha' | sed -n 's/.*"count": *\([0-9]*\).*/\1/p')" 1
# A favicon and a snapshot, made by the background work, as the bytes the fixture site gave.
session="$(session_token keeper keeper-pass)"
curl -sf -X POST -H "Authorization: Bearer $session" "$port_url/__jac/call/api/web_settings/change_profile" \
  -d '{"args":{"enable_favicons":true,"enable_automatic_html_snapshots":true}}' > /dev/null || { echo "FAIL could not change the profile"; exit 1; }
api POST 'bookmarks/?disable_scraping=1' "{\"url\":\"$fixture/page\"}" > /dev/null
favicon="" asset=""
for _ in $(seq 40); do
  list="$(api GET "bookmarks/?q=127.0.0.1")"
  favicon="$(echo "$list" | field favicon_url)"
  id="$(echo "$list" | sed -n 's/.*"results": *\[{"id": *\([0-9]*\).*/\1/p')"
  [ -n "$id" ] && asset="$(api GET "bookmarks/$id/assets/" | sed -n 's/.*"status": *"complete".*/yes/p; ')"
  [ -n "$favicon" ] && [ -n "$asset" ] && break
  sleep 1
done
[ -n "$favicon" ] && [ -n "$asset" ] || { echo "FAIL the favicon or snapshot was not made in 40 s"; exit 1; }
asset_id="$(api GET "bookmarks/$id/assets/" | sed -n 's/.*"results": *\[{"id": *\([0-9]*\).*/\1/p')"
icon_sum="$(curl -s "$favicon" | checksum)"
page_sum="$(api GET "bookmarks/$id/assets/$asset_id/download/" | checksum)"
expect "before restart: favicon is the fixture's" "$icon_sum" "$(curl -s "$fixture/favicon/127.0.0.1" | checksum)"
expect "before restart: snapshot is the fixture's page" "$page_sum" "$(curl -s "$fixture/page" | checksum)"
stop

start
expect "after restart: favicon bytes unchanged" "$(curl -s "$favicon" | checksum)" "$icon_sum"
expect "after restart: snapshot bytes unchanged" "$(api GET "bookmarks/$id/assets/$asset_id/download/" | checksum)" "$page_sum"
stop

start
expect "after restart: bookmark found by tag" "$(api GET 'bookmarks/?q=%23alpha' | sed -n 's/.*"count": *\([0-9]*\).*/\1/p')" 1
expect "after restart: title kept" "$(api GET 'bookmarks/?q=keep.example' | sed -n 's/.*"title": *"\([^"]*\)".*/\1/p')" Kept
expect "after restart: tags kept" "$(api GET 'tags/' | sed -n 's/.*"count": *\([0-9]*\).*/\1/p')" 3
expect "after restart: next id goes on" "$(api POST bookmarks/ '{"url":"https://keep.example/b"}' | sed -n 's/^{"id": *\([0-9]*\).*/\1/p')" 3
stop

exit "$failed"
