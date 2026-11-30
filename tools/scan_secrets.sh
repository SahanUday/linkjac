#!/usr/bin/env bash
# Fails if an Anthropic key's prefix is in a tracked file or anywhere in the history, or an env file was ever committed.
# Prints where, never the matching text: this runs where the log is public.
set -euo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
# The bracket keeps this file from matching its own pattern.
prefix='sk-ant[-]'
found=0

if [ "$(git rev-parse --is-shallow-repository)" != "false" ]; then
  echo "secret scan: shallow clone, the history cannot be scanned"; exit 1
fi

# git grep and git log exit with 0 or 1 here; anything else is a failed scan, not a clean one.
status=0
in_files="$(git grep -n -I -a -e "$prefix")" || status=$?
[ "$status" -le 1 ] || { echo "secret scan: git grep failed"; exit 1; }
if [ -n "$in_files" ]; then
  echo "key prefix in tracked files (file:line):"; cut -d: -f1,2 <<< "$in_files"; found=1
fi

# Changes (merges against each parent, binary files too), then commit and tag messages.
in_changes="$(git log --all -m --text -G"$prefix" --format='commit %h' --name-only)"
if [ -n "$in_changes" ]; then
  echo "key prefix added or removed in history:"; echo "$in_changes"; found=1
fi
in_messages="$(git log --all --grep="$prefix" --format='%h')"
in_tags="$(git for-each-ref --format='%(refname) %(contents)' refs/tags | grep -e "$prefix" | cut -d' ' -f1 || true)"
if [ -n "$in_messages$in_tags" ]; then
  echo "key prefix in commit or tag messages:"; printf '%s\n' $in_messages $in_tags; found=1
fi

env_files="$(git log --all -m --format= --name-only -- '.env' '.env.*' '**/.env' '**/.env.*' | sort -u)"
if [ -n "$env_files" ]; then
  echo "env files in history:"; echo "$env_files"; found=1
fi

[ "$found" -eq 0 ] || { echo "secret scan: FAILED. A key that was pushed must be revoked; removing the commit is not enough."; exit 1; }
echo "secret scan: clean ($(git ls-files | wc -l) tracked files, $(git rev-list --all --count) commits)"
