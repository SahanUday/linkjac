# Rechecks on neojac 0.5.7

| | Resolved | Resolved, pending removal | Still open | Changed | Needs human | Rechecked |
|---|---|---|---|---|---|---|
| Plugin family | 0 | 2 | 10 | 2 | 1 | 15 |
| Batch 1 | 11 | 0 | 6 | 3 | 0 | 20 |
| Batch 2 | 7 | 2 | 8 | 2 | 1 | 20 |
| Batch 3 | 0 | 2 | 8 | 2 | 0 | 12 |
| **Total** | **18** | **6** | **32** | **9** | **2** | **67** |

After the plugin ports (2026-12-01): GAP-046, GAP-056 and GAP-060 are recorded, so 21 resolved and 3 pending removal (GAP-026, GAP-043, GAP-049).

0 left. Not counted above: GAP-069 to GAP-073, found on 0.5.7 and recorded still open when logged.

## Plugin family (15 gaps, 2026-12-01)

Repros run in scratch projects under `timeout`; "docs" means the repro is a reading of 0.5.7's pages.

| Gap | Outcome | How | Seen |
|---|---|---|---|
| GAP-030 | still-open | run | `@restspec`: PUT, PATCH, DELETE are 404 |
| GAP-031 | still-open | run | exact path only: `/api/tags/5/` is 404 |
| GAP-032 | still-open | run, docs | the function reads no query, body or header |
| GAP-033 | still-open | run | 200 or 500 only |
| GAP-034 | still-open | run | `accounts` takes `Bearer`; `Token` is 401 |
| GAP-035 | still-open | run | `allroots()` does not count the test's root |
| GAP-036 | still-open | run | the runtime prints no `listening on` for a plugin transport |
| GAP-037 | still-open | docs, 030-033 | no way to extend `http`; a plugin is never imported |
| GAP-046 | resolved | run | `[auth] registration = false` refuses `register`; no admin way to add an account then, but `JAC_AUTH_REGISTRATION=true` and a restart. The sign-in form was not looked at |
| GAP-049 | resolved, **not yet recorded** | run | a `File` held by a node was read back after a restart |
| GAP-050 | changed | run, docs | `accountbook` is documented as extendable; declared by version, by repository and by the documented path from outside neojac's tree, it does not resolve |
| GAP-051 | still-open | docs | a plugin still cannot reach the graph or the store |
| GAP-052 | still-open | docs | no server-side caller id |
| GAP-053 | changed | docs | a page can call a plugin action; the reply is still a Session |
| GAP-059 | needs-human | docs | the repro needs the app; run again after the plugin work |

GAP-049 is recorded when its workaround is removed (`check` refuses `resolved` with a marker in place).

## Batch 1 (20 gaps, 2026-12-01)

| Gap | Outcome | How | Seen |
|---|---|---|---|
| GAP-027 | still-open | docs | accounts stay in the auth plugin's `accounts.db` |
| GAP-039 | still-open | run | `[spaces.api.transport]` and `[spaces.cli.transport]` still do not give each space its own |
| GAP-054 | still-open | run | `Rejected` from `caller` is 500 |
| GAP-055 | still-open | run | a new data directory does not exist when `open` runs |
| GAP-057 | changed | run | paths with no route are 404; POST, PUT and DELETE on a page's route are still 200 |
| GAP-002 | resolved | run | `absorb` makes `jac.toml` |
| GAP-003 | resolved | run | `pyproject.toml` taken in; the archwire it writes fails (GAP-072) |
| GAP-004 | changed | run, docs | still fetches TypeScript; the cache page now says so |
| GAP-005 | still-open | run | `docs section` takes no page heading |
| GAP-006 | changed | run | the whole run ends with an internal error (GAP-070, GAP-071) |
| GAP-007, 008, 009 | resolved | run | `with`, decorators, `try` port |
| GAP-010 | still-open | run | `super()` refused |
| GAP-011 | resolved | run | class attributes and an imported base port, in a project with the package installed |
| GAP-012, 013, 014, 015, 016 | resolved | run | `*args`, `lambda` and nested `def`, bytes and `del`, a global bound by code, an attribute not always bound port |

Port repros ran `--check` and a real port; the ported Jac was not run against the Python.

## Batch 2 (20 gaps, 2026-12-01)

| Gap | Outcome | How | Seen |
|---|---|---|---|
| GAP-017 to 023 | resolved | run | each repro accepted by port; ported output compiled, not run against the original; 019 needs `lit` installed |
| GAP-024 | still-open | run | nothing said of templates |
| GAP-025 | still-open | run | a test run keeps no store file |
| GAP-026 | resolved, **pending removal** | run | each test runs alone: the second test sees an empty `root` |
| GAP-028 | still-open | run | E1146 for a name only a test annex uses |
| GAP-029 | still-open | run | an aware `datetime` is refused |
| GAP-038 | changed | run | the message names signal 9, not memory; the default jobs still get killed |
| GAP-040 | needs-human | docs | the repro needs the app |
| GAP-041 | still-open | run | 64-bit `int` |
| GAP-042 | still-open | run | the docs' page example fails W3055 |
| GAP-043 | resolved, **pending removal** | browser | a page builds another space's `obj` with constant defaults and renders it |
| GAP-044 | still-open | run | no parameter before a fixed segment |
| GAP-045 | changed | run | unknown routes are 404; a missing resource under a route is 200 |
| GAP-047 | still-open | run | check clean, bundle fails |

## Batch 3 (12 gaps, 2026-12-01)

| Gap | Outcome | How | Seen |
|---|---|---|---|
| GAP-048 | still-open | run | E1146 for a name only a test annex uses |
| GAP-056 | resolved | run | `check` runs in a plugin's directory |
| GAP-058 | changed | run | the library is drawn (as Python, GAP-073); plugins are not |
| GAP-060 | resolved | run | `null` is taken for every optional type tried |
| GAP-061, 062 | still-open | run | hashing 7 to 12 times CPython; `--release` slower |
| GAP-063 | still-open | run | a blocking `flock` stops all threads |
| GAP-064 | still-open | run | no test time limit, nothing printed |
| GAP-065, 066 | still-open | docs | token in `localStorage`; no way to read a setting |
| GAP-067 | changed | run | memory far lower, but the whole directory cannot be checked (GAP-070) |
| GAP-068 | still-open | run, docs | `ByError` has no fields |

## Ports and return to baseline (2026-12-01)

| Check | 0.4.0 baseline | 0.5.7 |
|---|---|---|
| `neojac check`, app and each package | clean | clean |
| `neojac test -j 2`, app | 79 passed | 79 passed (before the one UI fix) |
| `neojac test`, plugins and libraries | not recorded | 31 passed |
| Parity, original | 214/214 | 214/214 |
| Parity, port | 213/214 (GAP-045) | 213/214 (GAP-045), after the GAP-074 fix; 211/214 before it |
| Guard, original / port | 46/46, 46/46 | port 46/46; original not run |
| Tag suggestions | 15/15 | 15/15 |
| Persistence | 5/5 | 5/5 |

`rest_bridge`: `transport` interface 2, HEAD answered with its head, its own 404 for non-GET requests removed. `linkauth`: `auth` interface 4, derives `AuthSettings`; `session_seconds` and `registration` are set in `app/jac.toml`; the device and mail steps are refused.

## Decision on the plugins

Port both; delete neither.

- `rest_bridge`: GAP-030 to GAP-033 and GAP-037 are still open, so the standard transport cannot serve linkding's `/api/`. Port to `transport` interface 2.
- `linkauth`: GAP-034 is still open (linkding's `Token` keyword), and with GAP-053 and GAP-059 the standard `accounts` plugin cannot make accounts or tell API tokens from sessions. Port to `auth` interface 4: derive `AuthSettings`, honour `registration`, refuse the device and mail steps. Not on `accountbook` (GAP-050).
