# Rechecks on neojac 0.5.7

| | Resolved | Resolved, pending removal | Still open | Changed | Needs human | Rechecked |
|---|---|---|---|---|---|---|
| Plugin family | 0 | 2 | 10 | 2 | 1 | 15 |
| Batch 1 | 11 | 0 | 6 | 3 | 0 | 20 |
| **Total** | **11** | **2** | **16** | **5** | **1** | **35** |

32 left. Not counted above: GAP-069 to GAP-072, found on 0.5.7 and recorded still open when logged.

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
| GAP-046 | resolved, **not yet recorded** | run | `[auth] registration = false` refuses `register`; no admin way to add an account then, but `JAC_AUTH_REGISTRATION=true` and a restart. The sign-in form was not looked at |
| GAP-049 | resolved, **not yet recorded** | run | a `File` held by a node was read back after a restart |
| GAP-050 | changed | run, docs | `accountbook` can be extended, but no documented way to declare it outside neojac's tree |
| GAP-051 | still-open | docs | a plugin still cannot reach the graph or the store |
| GAP-052 | still-open | docs | no server-side caller id |
| GAP-053 | changed | docs | a page can call a plugin action; the reply is still a Session |
| GAP-059 | needs-human | docs | the repro needs the app; run again after the plugin work |

GAP-046 and GAP-049 are recorded when their workaround is removed (`check` refuses `resolved` with a marker in place).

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

## Decision on the plugins

Port both; delete neither.

- `rest_bridge`: GAP-030 to GAP-033 and GAP-037 are still open, so the standard transport cannot serve linkding's `/api/`. Port to `transport` interface 2.
- `linkauth`: GAP-034 is still open (linkding's `Token` keyword), and with GAP-053 and GAP-059 the standard `accounts` plugin cannot make accounts or tell API tokens from sessions. Port to `auth` interface 4: derive `AuthSettings`, honour `registration`, refuse the device and mail steps. Not on `accountbook` (GAP-050).
