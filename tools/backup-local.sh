#!/usr/bin/env bash
# Archives the Claude Code setup that git does not hold (CLAUDE.md, .claude/) into the home directory,
# keeps the newest 5 archives and prints the path of the new one. Each name carries the date and time of its run.
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
out="$HOME/linkjac-local-backup-$(date +%F-%H%M%S).tgz"
part="$(mktemp "$out.XXXXXX")" # renamed when whole, so a failed run leaves the earlier archive as it was
trap 'rm -f "$part"' EXIT
tar -czf "$part" --exclude=__pycache__ CLAUDE.md .claude
mv -f "$part" "$out"
shopt -s nullglob
kept=("$HOME"/linkjac-local-backup-????-??-??*.tgz)
# Oldest first by the time written: a name from before names carried a time would sort wrongly.
((${#kept[@]})) && mapfile -t kept < <(ls -1tr -- "${kept[@]}")
for ((i = 0; i < ${#kept[@]} - 5; i++)); do rm -f -- "${kept[i]}"; done
echo "$out"
