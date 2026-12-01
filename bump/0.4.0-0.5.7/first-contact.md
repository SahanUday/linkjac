# First contact with neojac 0.5.7

2026-12-01, branch `bump/0.5.7`, no source edited. Commands run in `app/`; logs in `~/.claude-scratch/linkjac/bump-0.5.7/first-contact/`. `git status` afterwards showed no changed tracked file.

| Command | Exit | Result |
|---|---|---|
| `neojac check` | 1 | 3 errors |
| `neojac fmt --check .` | 1 | 16 errors |
| `capped --mem 4G -- neojac test -j 2` | 1 | 0 passed; 0 of 20 modules (none built) |
| `capped --mem 4G -- neojac build` | 1 | 3 errors |

## By diagnostic code

Counts are from the `test` log, which showed every code. All six are documented behaviour of 0.5.7: breaks of ours, not regressions.

| Code | Count | First message | What it is |
|---|---|---|---|
| E0182 | 14 | `admin.jac:4:5: expected an access tag, `pub`, `prot` or `priv`, found 'protect'` | `:protect` is `:prot` |
| E2230 | 2 | `jac.toml:12:1: the plugin 'rest_bridge' was written for version 1 of `transport`'s interface, and this neojac's is version 2` | also `linkauth`: `auth` 1, now 4 |
| E3059 | 1 shown | `jac.toml:5:1: [check.lint] ignore takes rules off a project's source, which only a project written by hand may` | all 5 `jac.toml` have the key |
| E0164 | 1 shown | `archwire.jac:2:5: expected a layer in a graph layers block, found 'Bookmarks and tags, ...'` | a docstring in a wiring block |
| E0001 | 1 shown | `archwire.jac:107:5: expected '-->', found 'edge'` | a docstring in `graph import`; gone once removed |
| E2093 | 1 | `archwire.jac:1:1: archwire.jac has syntax errors` | follows from the two above |

## What lies under these (scratch copy only)

In a clone at `~/.claude-scratch/linkjac/bump-0.5.7/probe`, never in the repo. Each layer: the edits made, then what `neojac check` in `app/` reported.

1. Removed the docstrings from the app's `archwire.jac`, wrote `:prot`, set `interface_ver` to 4 and 2, removed the `ignore` lines: `check` hung (GAP-069, new, regression).
2. Also removed the docstrings from the plugins' and libraries' `archwire.jac`: 86 errors. 9 E1281 (`linkauth` lacks `device`, `device_answer`, `device_session`, `checked`, `mails`, `mail_check`, `check`, `forgot`, `reset`), 1 E1053 (`linkauth` is not an `AuthSettings`), 1 E5160 (npm tree `web` not installed), 63 W3051 and 12 W3050 as errors.
3. Removed `[auth]` and the `linkauth` package, ran `neojac install` (exit 0; it added `web/` lines to `app/.gitignore`): 277 errors, all lint: 235 W3051 (docstring) and 42 W3050 (comment), in the app's modules and impl annexes. No other error was reported.

`rest_bridge` with `interface_ver = 2` drew no error. That is the compiler's conformance check only; nothing was served.

## Not seen yet

- Whether any test passes, anything builds, or parity holds on 0.5.7.
- Lint findings in test annexes, plugins and libraries.
- Whether `fmt --fix` with `[fmt] notes = true` keeps every marker and module description, and what it does with the docstrings in `archwire.jac`.
- Errors that only show once the lint errors are gone.

## Other changes at install

0.5.7 collects usage statistics and sends them with `build`, `test`, `install` and `dev` (`neojac docs telemetry`). `neojac telemetry off` was run before any of these: nothing had been sent, and the local record was deleted. `neojac update off` was run.
