---
id: GAP-077
title: A snapshot downloaded right after it completed answered 404 no such file, twice in one session, and did not repeat
kind: bug
severity: minor
status: open
area: files
milestone: M5
found: 2026-12-02
neojac: 0.5.7
fixed-in:
introduced-in:
command: curl <app>/api/bookmarks/<id>/assets/<asset id>/download/
code:
---

## Symptom
Unreproduced. In one session (Q1 spike, 2026-12-02), twice, the download of a snapshot of a 1-byte page answered `404` with the body `"no such file"` right after the asset's status turned `complete`. The download goes through `rest_bridge`, which asks the app's own `GET /__jac/files/<id>`. Seven later runs with the same page, and with pages of 2, 10 and 533 bytes, did not repeat it. A leftover server on the same port from an earlier run may have answered (my script); that was not shown either way. The first two occurrences were not captured in full: only the status line and the body were seen, no headers, no server log, no check of what was on disk.

## Repro
None found. The loop check `parity/test_jobs_snapshot_loop.py` (complete a snapshot, download it at once, 50 times) is the attempt; its result is under Rechecks.

```sh
neojac --version   # neojac 0.5.7
PARITY_TARGET=port parity/run.sh -k fifty_times
```

## Expected
A snapshot whose asset is `complete` downloads with `200` (`neojac docs apps/files`: a `File` is "kept whole before it returns").

## Workaround
None. Nothing in the code depends on it.

## Cause
Unknown. Guess: the asset's `complete` status became visible before the file's row was readable by the files route (an ordering in the write), or a stale server. Neither tested.

Next time: capture full output (status, all headers, body, the server log and a listing of the files folder) at the moment of the 404, before anything is restarted.

## Rechecks
- 2026-12-02 neojac 0.5.7: still-open. unreproduced: loop check (make a bookmark, wait for the snapshot, download at once, 50 times) 50 of 50 downloads were 200 with the page, on the port (3m19s) and on the original (2m17s)
