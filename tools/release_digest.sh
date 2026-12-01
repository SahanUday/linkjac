#!/usr/bin/env bash
# Commit subjects of the public neojac-releases repo between two release tags, grouped by release.
# You run it, in your own terminal, against your own clone. Claude Code never touches the repo.
#   git clone https://github.com/jaseci-labs/neojac-releases ~/neojac-releases   (once)
#   tools/release_digest.sh ~/neojac-releases 0.4.0 0.5.7 > bump/0.4.0-0.5.7/commits.md
set -euo pipefail
repo=${1:?clone directory}; from=${2:?from version}; to=${3:?to version}
git -C "$repo" fetch --tags --quiet
tags=$(git -C "$repo" tag --sort=v:refname | awk -v f="v$from" -v t="v$to" '$0==f{on=1} on{print} $0==t{exit}')
echo "# Commits $from to $to (subjects cut at 150 characters; grep, do not read whole)"
prev=""
for tag in $tags; do
  if [ -n "$prev" ]; then
    echo; echo "## $tag ($(git -C "$repo" log -1 --format=%ad --date=short "$tag"))"
    git -C "$repo" log --no-merges --format='%h %s' "$prev..$tag" | cut -c1-150 | sed 's/^/- /'
  fi
  prev=$tag
done
