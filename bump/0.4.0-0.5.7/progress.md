# Rechecks on neojac 0.5.7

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

## Decision on the plugins

Port both; delete neither.

- `rest_bridge`: GAP-030 to GAP-033 and GAP-037 are still open, so the standard transport cannot serve linkding's `/api/`. Port to `transport` interface 2.
- `linkauth`: GAP-034 is still open (linkding's `Token` keyword), and with GAP-053 and GAP-059 the standard `accounts` plugin cannot make accounts or tell API tokens from sessions. Port to `auth` interface 4: derive `AuthSettings`, honour `registration`, refuse the device and mail steps. Not on `accountbook` (GAP-050).
