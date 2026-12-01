---
id: GAP-050
title: The accounts plugin cannot be extended or wrapped: changing one thing about sign-in means writing a whole auth plugin
kind: limitation
severity: major
status: worked-around
area: auth
milestone: M6
found: 2026-11-26
neojac: 0.4.0
command: neojac docs apps/plugins
code:
---

## Symptom
linkding needs two changes to sign-in: take `Authorization: Token <key>` as well as `Bearer` (GAP-034) and offer no sign-up (GAP-046). The standard `accounts` plugin has settings for neither, and nothing lets a project change one method of it and keep the rest: a plugin may import only its abstraction's contract, `common.contract`, its own declared libraries and the standard library, and never another plugin (`neojac docs apps/plugins`, "What a plugin imports": E2233, E2218). So the project writes a whole `Auth` plugin: password hashing, sessions, the sign-in form's description and the account storage, which `accounts` already has.

On 0.5.7 (2026-12-01): the docs name an extension point. A library, `accountbook`, gives `AccountsAuth`, an `Auth` a plugin extends by writing the `Book` (seventeen methods) its accounts are kept in (`neojac docs apps/plugins`, "What a plugin imports"). No page read says how a project outside neojac's tree declares it: the one example of such a library (`sqlfile`) is declared by a relative path into neojac's tree, and a scratch plugin got W1100 (`cannot find module 'accountbook'`) with no entry, E5158 with `accountbook = {}` and E5161 (nothing at `eco/jac/accountbook`) with a version. The standard `accounts` plugin itself still cannot be extended (E2218). Not tried: `neojac install` of a version, or the path into the tree, which this project's rules leave closed.

Each declaration form, tried on 0.5.7 (2026-12-01) from a plugin outside neojac's tree that imports `AccountsAuth` and `Book` from `accountbook`, with `neojac install` and then `neojac check`:

| `[packages] accountbook =` | `neojac install` (exit 1) | `neojac check` (exit 1) |
|---|---|---|
| `"0.5"` | E5161, `not installed as the project asks, version 0.5 or later, below 0.6.0: nothing is at 'eco/jac/accountbook'` | E5161, the same |
| `{ git = "https://example.com/accountbook.git", rev = "v0.5.7" }` | `git clone failed: fatal: repository ... not found` | E5161, `run neojac install` |
| `{ path = "../../../libraries/accountbook" }`, the form `apps/plugins` shows for `sqlfile` | E2216, `no jac.toml is there` | E2216, the same |

No page read names a repository or a registry that gives `accountbook`, so the repository form was tried with a placeholder address only. Not tried: a path into the installed release's own files, which this project's rules leave closed. `linkauth` therefore stays on its own `Auth`.

## Repro
```sh
neojac --version                      # neojac 0.4.0 (linux-x86_64, bdb6b2746f64)
neojac docs apps/plugins              # "Writing a plugin", "What a plugin imports"
neojac docs apps/server               # "The accounts plugin": its settings
neojac docs auth.contract             # the Auth interface: open, caller, asks, answer, leave
```

## Expected
Documented, so a limitation: a way to extend or wrap a standard plugin (or settings on `accounts` for accepted keywords and closed registration). `neojac docs search "auth plugin"` found no page that does so.

## Workaround
`plugins/linkauth`, an auth plugin of the project's own (`WORKAROUND(GAP-050)`). Not used from `accounts`: its limits on sign-in attempts (linkding has none).

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: changed. apps/plugins now offers the library accountbook (AccountsAuth + a 17-method Book); a scratch plugin cannot declare it by name (W1100, E5158, E5161) and the documented form is a path into neojac's tree; accounts itself still not extendable
- 2026-12-01 neojac 0.5.7: changed. accountbook by version: E5161; by git (placeholder address, docs name none): clone fails; by the documented relative path: E2216. No form tried gives a plugin outside neojac's tree the library
