#!/usr/bin/env bash
# Archives the Claude Code setup that git does not hold (CLAUDE.md, .claude/) into the home directory,
# keeps the newest 5 archives and prints the path of the new one. A second run on one day replaces that day's.
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
out="$HOME/linkjac-local-backup-$(date +%F).tgz"
part="$(mktemp "$out.XXXXXX")" # renamed when whole, so a failed run leaves the earlier archive as it was
trap 'rm -f "$part"' EXIT
tar -czf "$part" --exclude=__pycache__ CLAUDE.md .claude
mv -f "$part" "$out"
shopt -s nullglob
kept=("$HOME"/linkjac-local-backup-????-??-??.tgz) # the dates in the names put the oldest first
for ((i = 0; i < ${#kept[@]} - 5; i++)); do rm -f -- "${kept[i]}"; done
echo "$out"
