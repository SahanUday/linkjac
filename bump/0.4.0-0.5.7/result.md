# Result: neojac 0.4.0 to 0.5.7

2026-12-02, branch `bump/0.5.7`, not merged and not pushed. Every number below is from a command named in the last column or in `baseline.md`, `progress.md`, `first-contact.md` and `lint-trial.md` of this directory.

## Before and after

| | 0.4.0 | 0.5.7 | Command |
|---|---|---|---|
| Gaps | 67 | 74 (7 found on 0.5.7: GAP-069 to GAP-075) | `python3 tools/gaps.py status --brief` |
| Open / worked around / resolved | 34 / 33 / 0 | 23 / 28 / 23 | same |
| Not resolved: blocker / major / minor / nit | 0 / 20 / 35 / 12 | 0 / 18 / 25 / 8 | same |
| Regressions | 0 | 3 (GAP-069 minor, GAP-074 major, GAP-075 minor) | same |
| Rechecked on this version | none | 74 of 74 (23 resolved, 1 resolved with its workaround in the code, 9 changed, 41 still open) | `## Rechecks` lines of `gaps/` |
| `WORKAROUND` markers | 69 in 33 gaps | 54 in 28 gaps | the `scan_code()` of `tools/gaps.py` |
| `neojac check`, app and each package | clean | clean | `neojac check` in `app/`, each plugin and library |
| `neojac fmt --check` | clean | clean | `neojac fmt --check .` in `app/` |
| App tests | 79 passed | 79 passed (20 of 20 modules; 48 s warm; cold at `-j 2`: 8m13s against 133 s on 0.4.0, logged as GAP-075) | `capped --mem 4G -- neojac test -j 2` in `app/` |
| Plugin and library tests | not recorded | 31 passed (`linkauth` 20, `rest_bridge` 8, `refusal` 1, `token_header` 2) | `neojac test -j 2` in each |
| Parity, original | 214/214 | 214/214 | `parity/run.sh` |
| Parity, port | 213/214 (GAP-045) | 213/214 (GAP-045), after the GAP-043 change | `PARITY_TARGET=port parity/run.sh` |
| Guard, port | 46/46 | 46/46 | `PARITY_TARGET=port PARITY_SUITE=guard parity/run.sh` |
| Tag suggestions, port only | 15/15 | 15/15 | `PARITY_TARGET=port PARITY_SUITE=llm parity/run.sh` |
| Persistence | 5/5 | 5/5 | `capped --mem 4G -- tools/check_persistence.sh` |
| Tool tests | | `test_gaps.py` 22, `bump.py selftest` 20, guard 19, all pass | `python3 tools/test_gaps.py` and the others |

The first parity run of the port gave 211/214. Two browser checks failed on a dropped coroutine (GAP-074); only the parity suite caught it. After the fix, 213/214.

## What the bump changed in the project

- `:protect` is `:prot`; the docstrings of `archwire.jac` moved to `notes/archwire.md`.
- Lint policy of 0.5: comments and docstrings moved to `notes/<module>.md` by `neojac fmt --fix`; `[fmt] notes = true` in all five `jac.toml`; the gap tool now counts a marker anywhere under a declaration heading.
- The npm table is `[npm."eco/web"]`, with the same pins.
- `rest_bridge` on `transport` interface 2, `linkauth` on `auth` interface 4.
- The list and tag pages hold the server's objects as state; the Archive button's prop is typed.
- `NEOJAC_TELEMETRY=off` in `.claude/settings.json`; the guard blocks the install backups and a shell write of `human_mode`.

## Workarounds removed

| Gap | Workaround | Removed in |
|---|---|---|
| GAP-056 | four comments: check a package on its own with one file | the plugin ports |
| GAP-060 | the body left out when it is not text, in the bridge and two notes of `rest.jac` | the plugin ports |
| GAP-046 | `linkauth` refusing sign-up as its own rule; now `[auth] registration = false` | the plugin ports |
| GAP-057 | the bridge's own 404 for a non-GET outside `/api/` | the plugin ports (the gap stays open: a POST to a real page route is 200) |
| GAP-026 | three tests that named their data apart | its own commit |
| GAP-043 | one state each in the list and tag pages | its own commit |

Resolved but the workaround still in the code: **GAP-049** (`Asset.data` and `Favicon.data` as base64 text). Its removal is a separate slice after the merge.

## Gaps 0.5.7 resolved, by severity

| Severity | Gaps |
|---|---|
| blocker | none |
| major | GAP-011, GAP-046, GAP-060; **GAP-049 with its workaround still in the code** |
| minor | GAP-003, GAP-007, GAP-008, GAP-009, GAP-012, GAP-013, GAP-015, GAP-016, GAP-018, GAP-019, GAP-020, GAP-021, GAP-022, GAP-043, GAP-056 |
| nit | GAP-002, GAP-014, GAP-017, GAP-023, GAP-026 |

GAP-007 to GAP-023 except GAP-010 are port refusals found resolved by `neojac port --check` and a real port into scratch: accepted by port; ported output compiled, not run against the original. GAP-002 and GAP-003 are absorb gaps.

## New on 0.5.7

GAP-069 `check` hangs on a package's wiring error with a browser space and a new cache; GAP-070 and GAP-071 `port` internal errors; GAP-072 `absorb` writes an archwire that fails; GAP-073 `arch` draws a Jac library as Python; GAP-075 a cold `neojac test` is 3.7 times slower at the same `-j`; GAP-074 an async call through `any` is dropped silently.

## Still unknown

- The cold test time: the 8m13s was measured at `-j 2`, under an 8 GB cap with no swap, with an empty cache, the method of the 0.4.0 figure of 133 s, and is comparable with it except that the app has one more module and four more tests and each is one run (GAP-075). The 8 minutes first given in `progress.md` came from a run under a 4 GB cap with a cache already used, and is not comparable.

- Whether the ported Python of the resolved port gaps behaves as the original: it was compiled, not run.
- A real provider's cost: only the stand-in model was run (`adopt.md`).
- GAP-049: how `File` serves linkding's favicon and download paths.
- CI on this branch, and the site as GitHub builds it: neither has run.
- The original's guard suite was not rerun; it does not depend on neojac.
- The new skills were not read against the docs for contradictions.
