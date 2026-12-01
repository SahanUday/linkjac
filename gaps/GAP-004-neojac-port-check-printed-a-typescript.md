---
id: GAP-004
title: neojac port --check printed a TypeScript fetch line the port docs do not mention
kind: docs
severity: nit
status: open
area: port
milestone: M0
found: 2026-11-23
neojac: 0.4.0
command: neojac port --check bookmarks
code: 
---

## Symptom
The first `neojac port --check bookmarks` over the linkding copy printed `neojac: fetching TypeScript 6.0.3, which reads JavaScript's types` before any result. Later runs did not print it. `neojac docs toolchain/port` and `neojac help port` say `--check` writes nothing and do not mention a download.

On 0.5.7 (2026-12-01): the same message, with an empty cache. `neojac docs toolchain/cache` now says the TypeScript in the cache is fetched again by the next command that needs it; `toolchain/port` and the porting pages still say nothing of it.

## Repro
```sh
neojac --version
cd <copy of linkding>
neojac port --check bookmarks 2>&1 | head -2   # first run only, as far as seen
```

## Expected
`neojac docs toolchain/port` or `neojac docs interop/port-javascript` says that porting JavaScript needs a one-time download and where it is kept.

## Workaround
None.

## Cause
Guess: the TypeScript compiler is downloaded on first use and cached; not confirmed. It was not re-tested with the cache cleared.

## Rechecks
- 2026-12-01 neojac 0.5.7: changed. port --check on a .ts file with an empty NEOJAC_CACHE_DIR still prints 'fetching TypeScript 6.0.3'; toolchain/cache now says it is fetched again when needed; the port pages say nothing
