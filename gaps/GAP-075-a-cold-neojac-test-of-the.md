---
id: GAP-075
title: A cold neojac test of the app takes 8 minutes on 0.5.7 where it took 133 seconds on 0.4.0, at the same -j
kind: regression
severity: minor
status: open
area: test
milestone: M8
found: 2026-12-02
neojac: 0.5.7
fixed-in:
introduced-in: 0.5.7
command: neojac test -j 2
code:
---

## Symptom
A cold `neojac test -j 2` of `app/` (a new build cache, a cgroup of 8 GB with no swap) took 8 minutes 13 seconds on 0.5.7 (79 tests, 20 modules, peak 3852 MiB, no process killed). The same method on 0.4.0, recorded in the table of GAP-038 on 2026-12-01 (the 0.4.0 copy of the app: 75 tests, 19 modules), took 133 seconds at `-j 2`, peak 3261 MiB: 3.7 times as long. A warm run on 0.5.7 takes 48 seconds.

Comparable: the same `-j`, the same memory cap, a cold cache, the same machine and the same way of copying the project. Not equal: the project has one more module and four more tests than on 0.4.0, and each number is one run (0.4.0 is no longer installed, so its figure could not be taken again).

## Repro
```sh
neojac --version                      # neojac 0.5.7
work=$(mktemp -d); mkdir $work/cache && cp -r app plugins libraries $work/
find $work -name .jac -type d -prune -exec rm -rf {} + ; rm -rf $work/app/dist $work/app/eco/web/node_modules
cd $work/app && neojac install --frozen
NEOJAC_CACHE_DIR=$work/cache systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -- bash -c '
  timeout 880 neojac test -j 2           # 79 passed; 20 of 20 modules passed in 8m 13s
  group=/sys/fs/cgroup$(cut -d: -f3 /proc/self/cgroup)
  cat $group/memory.peak'
```

## Expected
`neojac docs toolchain/test` says each test now runs as a run of its runner by itself, and `-j` is the number of processors builds and tests share; it gives no time. A test run of the same project was expected to take about as long as before.

## Workaround
None.

## Cause
Guess: starting the module afresh for each of the 79 tests (`neojac docs toolchain/test`, "What a run does") costs more than running them in one process, and `-j 2` leaves two slots for builds and tests together. Not measured apart.

<!-- ## Rechecks: made by `python3 tools/gaps.py recheck`, one line each. `fixed-in` is set by it; `introduced-in` is for kind regression. -->

## Rechecks
- 2026-12-02 neojac 0.5.7: still-open. repro run when logged: 8m13s, 79 passed, peak 3852 MiB, no oom_kill; 0.4.0 took 133 s at -j 2 by the table of GAP-038
