#!/usr/bin/env bash
# Runs every parity check against one target and writes {"passed": n, "total": m}.
# PARITY_TARGET=original (default): starts the original from reference/ on a new data directory, writes parity/results.json.
# PARITY_TARGET=port: builds app/, starts it on a fresh data directory, writes parity/results-port.json.
# LINKDING_URL + LINKDING_TOKEN: check a server that is already running (results.json).
# PARITY_SUITE=llm (port only): the checks of tag suggestions (llm_checks.py), with a stand-in for the model; writes results-llm-port.json.
# PARITY_SUITE=sweep: sweep_checks.py, whether a removed snapshot's bytes are freed; on the port from a copy of app/ whose sweep runs every 2 s (the real one runs hourly); writes results-sweep[-port].json.
# PARITY_NO_AGING=1 and PARITY_COPY_EDIT='<sed script>' (sweep suite, port): a control without the aging, and a mutant of the copy's background work.
# PARITY_FILES='<test files>' (main suite): only those files, for one slice; the count is then that of the files.
# PARITY_ORIGINAL=<folder>: a copy of the original (a mutant) instead of reference/linkding.
# PARITY_SUITE=guard: only the address guard checks (guard_checks.py), in a network namespace of their own (netns.sh); writes results-guard[-port].json.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
source "$here/../tools/served_port.sh"
suite="${PARITY_SUITE:-main}"
if [ "$suite" = "guard" ] && [ -z "${PARITY_IN_NETNS:-}" ]; then # the whole run is capped from outside: capped cannot be used inside the namespace
  exec capped --mem 4G -- env UV_OFFLINE=1 bash "$here/netns.sh" bash "$here/run.sh" "$@"
fi
cap=(capped --mem 4G --)
[ -n "${PARITY_IN_NETNS:-}" ] && cap=()
original="${PARITY_ORIGINAL:-$here/../reference/linkding}"
target="${PARITY_TARGET:-original}"
results="results"
[ "$suite" = "guard" ] && results="results-guard"
[ "$suite" = "llm" ] && results="results-llm"
[ "$suite" = "sweep" ] && results="results-sweep"
[ "$suite" = "llm" ] && [ "$target" != "port" ] && { echo "the original has no tag suggestions: PARITY_SUITE=llm runs with PARITY_TARGET=port"; exit 1; }
export PARITY_RESULTS="$here/$results.json"
[ "$target" = "port" ] && PARITY_RESULTS="$here/$results-port.json"
rm -f "$PARITY_RESULTS"

server_pid=""
worker_pid=""
fixture_pid=""
model_pid=""
work=""
stop_server() {
  [ -n "$fixture_pid" ] && kill -- "-$fixture_pid" 2>/dev/null || true
  [ -n "$model_pid" ] && kill -- "-$model_pid" 2>/dev/null || true
  if [ -n "$worker_pid" ]; then # the task worker finishes its running task before it stops, so give it a moment, then end it
    kill -- "-$worker_pid" 2>/dev/null || true
    for _ in 1 2 3 4 5 6; do kill -0 "$worker_pid" 2>/dev/null || break; sleep 0.5; done
    kill -9 -- "-$worker_pid" 2>/dev/null || true
  fi
  [ -n "$server_pid" ] && kill -- "-$server_pid" 2>/dev/null || true
  [ -n "$work" ] && rm -rf "$work" || true
}
trap stop_server EXIT

# Both apps may fetch from the fixture's address and no other private one (the original's own setting, read by the port too).
export LD_ALLOWED_INTERNAL_HOSTS=127.0.0.1
checks=(.)
if [ "$suite" = "guard" ]; then # guard_checks.py says what each entry is for
  export LD_ALLOWED_INTERNAL_HOSTS="10.88.0.0/16, NAMED.test ,.sub.test,[fd88::1]"
  export FIXTURE_EVERY_ADDRESS=1
  checks=(guard_checks.py)
fi
# The local web site every network check points at, so no check touches the internet (parity/fixture_server.py).
fixture_port="${FIXTURE_PORT:-9100}"
ss -ltn | grep -q ":$fixture_port " && { echo "port $fixture_port is busy"; exit 1; }
setsid python3 "$here/fixture_server.py" "$fixture_port" >/dev/null 2>&1 &
fixture_pid=$!
export FIXTURE_URL="http://127.0.0.1:$fixture_port"
wait_for "$FIXTURE_URL/__seen"
# The favicon provider is the fixture site too.
export LD_FAVICON_PROVIDER="$FIXTURE_URL/favicon/{domain}"
export LD_ENABLE_SNAPSHOTS=True
[ "$suite" = "sweep" ] && checks=(sweep_checks.py)
[ -n "${PARITY_FILES:-}" ] && [ "$suite" = "main" ] && read -r -a checks <<< "$PARITY_FILES"
# No run may reach a model: suggestions are off, except in their own suite, which points them at a stand-in with a made-up key.
unset LINKJAC_TAG_SUGGESTIONS ANTHROPIC_API_KEY
if [ "$suite" = "llm" ]; then
  model_port="${MODEL_PORT:-9200}"
  ss -ltn | grep -q ":$model_port " && { echo "port $model_port is busy"; exit 1; }
  setsid python3 "$here/model_stand_in.py" "$model_port" >/dev/null 2>&1 &
  model_pid=$!
  export MODEL_URL="http://127.0.0.1:$model_port"
  wait_for "$MODEL_URL/__seen"
  export LINKJAC_TAG_SUGGESTIONS=True ANTHROPIC_API_KEY=stand-in-key JAC_LLM_ADDRESS="$MODEL_URL"
  checks=(llm_checks.py)
fi

if [ -z "${LINKDING_URL:-}" ] && [ "$target" = "original" ]; then
  port="${PARITY_PORT:-8000}"
  ss -ltn | grep -q ":$port " && { echo "port $port is busy"; exit 1; }
  cd "$original"
  # Background tasks stay on: the account that wants favicons and snapshots is parity3 alone. The real single-file needs a browser, so a script that only fetches the page stands in.
  export LD_SINGLEFILE_PATH="$here/single_file_stub.py" LD_SINGLEFILE_UBLOCK_OPTIONS=""
  # Everything the original writes goes into a new directory (original_settings.py); reference/linkding/data is left alone.
  work="$(mktemp -d)"
  mkdir "$work/favicons" "$work/previews" "$work/assets"
  export PARITY_ASSET_DIR="$work/assets"
  export PARITY_DATA="$work" DJANGO_SETTINGS_MODULE=original_settings PYTHONPATH="$here" PYTHONDONTWRITEBYTECODE=1
  uv run manage.py migrate --noinput > "$work/migrate.log" 2>&1 || { cat "$work/migrate.log"; exit 1; }
  users="$(uv run manage.py shell < "$here/ensure_original_user.py")"
  LINKDING_TOKEN="$(echo "$users" | sed -n 's/^TOKEN=//p')"
  LINKDING_TOKEN_OTHER="$(echo "$users" | sed -n 's/^TOKEN_OTHER=//p')"
  LINKDING_TOKEN_JOBS="$(echo "$users" | sed -n 's/^TOKEN_JOBS=//p')"
  LINKDING_TOKEN_SHARING="$(echo "$users" | sed -n 's/^TOKEN_SHARING=//p')"
  LINKDING_TOKEN_SETTINGS="$(echo "$users" | sed -n 's/^TOKEN_SETTINGS=//p')"
  export LINKDING_TOKEN LINKDING_TOKEN_OTHER LINKDING_TOKEN_JOBS LINKDING_TOKEN_SHARING LINKDING_TOKEN_SETTINGS
  setsid uv run manage.py runserver "127.0.0.1:$port" --noreload >/dev/null 2>&1 &
  server_pid=$!
  setsid uv run manage.py run_huey >/dev/null 2>&1 &
  worker_pid=$!
  export LINKDING_URL="http://127.0.0.1:$port"
  wait_for "$LINKDING_URL/login/"
elif [ -z "${LINKDING_URL:-}" ] && [ "$target" = "port" ]; then
  port="${PARITY_PORT:-8010}"
  ss -ltn | grep -q ":$port " && { echo "port $port is busy"; exit 1; }
  work="$(mktemp -d)"
  build_root="$here/.."
  if [ "$suite" = "sweep" ]; then # a copy whose hourly sweep runs every 2 s, built where the repository's own app/ is not touched
    build_root="$work/repo"
    mkdir -p "$build_root"
    for part in app plugins libraries; do cp -r "$here/../$part" "$build_root/$part"; done
    rm -rf "$build_root/app/dist" "$build_root/app/.jac"
    sed -i 's/@schedule(interval=3600.0)/@schedule(interval=2.0)/' "$build_root/app/jobs/background.jac"
    [ -n "${PARITY_COPY_EDIT:-}" ] && sed -i "$PARITY_COPY_EDIT" "$build_root/app/jobs/impl/background.impl.jac" # a sed script that makes a mutant of the copy
    grep -q 'interval=2.0)' "$build_root/app/jobs/background.jac" && [ "$(grep -c 'interval=2.0' "$build_root/app/jobs/background.jac")" = 2 ] || { echo "the copy's sweep interval was not changed"; exit 1; }
  fi
  build_port "$build_root" "$work/build.log" "${cap[@]}"
  export PARITY_ASSET_DIR="$work/data/files" PARITY_FILES_DB="$work/data/files/files.db"
  [ "${PARITY_NO_AGING:-}" = 1 ] && unset PARITY_FILES_DB # control: the files are not made older, so the sweep may not take them yet
  export PARITY_CLI="$cli_bin"
  # The superuser makes the three parity accounts.
  export LD_SUPERUSER_NAME=parity-admin LD_SUPERUSER_PASSWORD=parity-admin-pass
  start_port "$work/data" "$port" "$work/server.log"
  export LINKDING_URL="$port_url"
  register() { # username: the account, then an API token of it
    ask_auth add_user "{\"admin\":\"$LD_SUPERUSER_NAME\",\"admin_password\":\"$LD_SUPERUSER_PASSWORD\",\"username\":\"$1\",\"password\":\"parity-pass\"}" > /dev/null
    api_token "$1" parity-pass parity
  }
  LINKDING_TOKEN="$(register parity)"
  LINKDING_TOKEN_OTHER="$(register parity2)"
  LINKDING_TOKEN_JOBS="$(register parity3)"
  LINKDING_TOKEN_SHARING="$(register parity4)"
  LINKDING_TOKEN_SETTINGS="$(register parity5)"
  [ -n "$LINKDING_TOKEN" ] && [ -n "$LINKDING_TOKEN_OTHER" ] && [ -n "$LINKDING_TOKEN_JOBS" ] && [ -n "$LINKDING_TOKEN_SHARING" ] && [ -n "$LINKDING_TOKEN_SETTINGS" ] || { echo "could not make the parity users on the port"; exit 1; }
  export LINKDING_TOKEN LINKDING_TOKEN_OTHER LINKDING_TOKEN_JOBS LINKDING_TOKEN_SHARING LINKDING_TOKEN_SETTINGS
  # The profile has no API in either app: the original's accounts were set up by its shell script, these by the port's own settings function.
  # WORKAROUND(GAP-059): a page's call cannot be made with an API token.
  change_profile() { # username favicons snapshots [sharing]: a page's call, so it takes a signed-in session
    curl -sf -X POST -H "Authorization: Bearer $(session_token "$1" parity-pass)" "$LINKDING_URL/__jac/call/api/web.settings/change_profile" \
      -d "{\"args\":{\"enable_favicons\":$2,\"enable_automatic_html_snapshots\":$2,\"enable_sharing\":${3:-false}}}" >/dev/null \
      || { echo "could not change the profile of $1 with a signed-in session"; exit 1; }
  }
  change_profile parity false
  change_profile parity2 false
  change_profile parity3 true
  change_profile parity5 false
  change_profile parity4 false true # the one account with sharing on, as the original's is (ensure_original_user.py)
fi

# A server this script started holds nothing yet; one that does is not the clean start the checks assume.
if [ -n "$server_pid" ]; then
  for token in "$LINKDING_TOKEN" "$LINKDING_TOKEN_OTHER" "$LINKDING_TOKEN_JOBS" "$LINKDING_TOKEN_SHARING" "$LINKDING_TOKEN_SETTINGS"; do
    for path in bookmarks/ bookmarks/archived/ tags/; do
      curl -sf -m 10 -H "Authorization: Token $token" "$LINKDING_URL/api/$path" | grep -q '"count": *0,' \
        || { echo "not a clean start: $path of a parity account is not empty"; exit 1; }
    done
  done
fi

cd "$here"
"${cap[@]}" uv run --with pytest --with httpx --with playwright pytest -q -p no:cacheprovider "${checks[@]}" "$@" || status=$?
cat "$PARITY_RESULTS"
exit "${status:-0}"
