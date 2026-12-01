---
id: GAP-067
title: neojac port --check on linkding's bookmarks/ (251 sources) needs 6.5 GB of memory, and under a 4 GB cap is killed with no output
kind: limitation
severity: minor
status: open
area: port
milestone: M7
found: 2026-12-01
neojac: 0.4.0
command: neojac port --check bookmarks
code:
---

## Symptom
`neojac port --check bookmarks` on a copy of linkding's `bookmarks/` was killed twice under a 4 GB memory cap (exit 137), once with its `static/` folder and once without; the only output was the cap wrapper's own lines. Under a 7 GB cap the run without `static/` finished (exit 1, `197 sources refused`, as in GAP-006) with a peak of 6482 MiB in 85 s. Peak memory grew with the number of sources: 18 sources (`bookmarks/services`) 772 MiB, 82 sources (`bookmarks/tests`) 2898 MiB, 251 sources 6482 MiB. One run each. Whether the same command used as much memory on 2026-11-23, when GAP-006 was first filed, was not recorded.

On 0.5.7 (2026-12-01): the repro ends early with an internal error (GAP-070, GAP-071). With `bookmarks/frontend` removed as well, 229 sources are checked under a 4 GB cap, peak 635 MiB, one run.

## Repro
```sh
neojac --version                      # neojac 0.4.0 (linux-x86_64, bdb6b2746f64)
mkdir -p ~/.claude-scratch/linkjac/linkding-m0 && cd ~/.claude-scratch/linkjac/linkding-m0
cp -r <repo>/reference/linkding/bookmarks . && rm -rf bookmarks/static      # linkding at 27b7303
systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=1G -- neojac port --check bookmarks       # killed, exit 137
systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=0 -- bash -c '
  neojac port --check bookmarks > ../port-check-bookmarks.log 2>&1; echo exit $?
  group=/sys/fs/cgroup$(cut -d: -f3 /proc/self/cgroup); cat $group/memory.peak'
```

## Expected
`neojac help port` and `neojac docs toolchain/port` take a directory as "every source under it that port translates" and say nothing about the memory a run needs; no line about memory was found by searching the page. A check that writes nothing was expected to run on 251 small files within a few GB.

## Workaround
Give the run a higher cap (7 GB, on this 11 GB machine), or check one folder at a time. No code in the repository is affected.

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: changed. the repro (bookmarks without static/) now ends early on an internal error (GAP-070); with frontend/ left out too, 229 sources finish under 4 GB at a peak of 635 MiB, against 6482 MiB for the larger set before
