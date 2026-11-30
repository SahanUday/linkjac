# Building and serving the port, and asking its auth plugin for credentials: shared by parity/run.sh and tools/check_persistence.sh.
# Source it. It needs: curl, neojac.

# build_port <repo root> <log> [command prefix...]: builds app/ and sets api_bin and cli_bin.
build_port() {
  local root="$1" log="$2"
  shift 2
  (cd "$root/app" && "$@" neojac build > "$log" 2>&1) || { cat "$log"; return 1; }
  api_bin="$(ls -d "$root"/app/dist/api-*-* 2>/dev/null | head -1)"
  [ -d "$api_bin" ] && api_bin="$api_bin/api" # an app that serves pages is built as a directory
  [ -x "$api_bin" ] || { echo "no binary under app/dist"; return 1; }
  cli_bin="$(ls "$root"/app/dist/cli-*-* | head -1)"
}

# wait_for <url>: until the server there answers, for half a minute.
wait_for() {
  local tries
  for tries in $(seq 60); do
    curl -s -m 2 -o /dev/null "$1" && return 0
    sleep 0.5
  done
  echo "server did not answer at $1"; return 1
}

# start_port <data directory> <port> <log>: serves api_bin in a process group of its own; sets server_pid and port_url.
# The first account comes from LD_SUPERUSER_NAME and LD_SUPERUSER_PASSWORD, as linkding's does.
start_port() {
  JAC_API_DATA="$1" JAC_API_LISTEN="127.0.0.1:$2" setsid "$api_bin" > "$3" 2>&1 &
  server_pid=$!
  port_url="http://127.0.0.1:$2"
  wait_for "$port_url/__jac/auth/" || { cat "$3"; return 1; }
}

# ask_auth <action> <JSON>: one action of the auth plugin; prints the reply.
ask_auth() { curl -s -m 20 -X POST "$port_url/__jac/auth/$1" -d "$2"; }

token_of_reply() { sed -n 's/.*"token": *"\([0-9a-f]*\)".*/\1/p'; }

# api_token <user> <password> <token name>: a new API token, which opens /api/ only.
api_token() { ask_auth create_token "{\"username\":\"$1\",\"password\":\"$2\",\"name\":\"$3\"}" | token_of_reply; }

# session_token <user> <password>: a new signed-in session, which pages and the command line act with.
session_token() { ask_auth login "{\"username\":\"$1\",\"password\":\"$2\"}" | token_of_reply; }
