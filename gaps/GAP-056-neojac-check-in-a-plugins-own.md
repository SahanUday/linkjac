---
id: GAP-056
title: neojac check in a plugin's own directory stops with E5152 'no main.jac', though the plugins page says it checks the plugin
kind: docs
severity: minor
status: resolved
area: cli
milestone: M6
found: 2026-11-26
neojac: 0.4.0
command: neojac check (in plugins/linkauth)
code: E5152
fixed-in: 0.5.7
---

## Symptom
`neojac check` run in a plugin package's directory (a `jac.toml` with `kind = "plugin"`, an `archwire.jac` with layers only) exits with `error[E5152]: the Jac project '.' has no main.jac, the program it is`; `neojac check .` says the same. The plugins page says that command is how a plugin is checked on its own. `neojac check a.jac b.jac` is refused too (it takes one program). `neojac test .` in the same directory builds and runs the plugin's tests, and `neojac check` in the app that declares the plugin passes.

## Repro
```sh
neojac --version                      # neojac 0.4.0 (linux-x86_64, bdb6b2746f64)
mkdir demo && cd demo
printf '[project]\nname = "demo"\nkind = "plugin"\n\n[plugin]\nfills = "limits"\ninterface_ver = 1\nclass = "demo.m.Demo"\n\n[check.lint]\nignore = ["strip-comments", "strip-docstrings"]\n' > jac.toml
printf 'graph layers { layer limits { m; } }\n' > archwire.jac
printf '"""Demo."""\n\nimport from common.contract { Host }\nimport from limits.contract { Limits }\n\nobj Demo(Limits) {}\n' > m.jac
neojac check
neojac docs apps/plugins | grep -n "plugin's own directory"
```

2026-11-30: `neojac check <module>.jac` does run in a plugin's directory (it takes one program), and on `plugins/linkauth/keyring.jac` it reported a lint error in `ledger.jac` (W3002) that `neojac check` in `app/` and `neojac test` in the plugin had passed over since M6 S1. It also holds the wiring to `archwire.jac`, tried the same day on a scratch copy of `linkauth`: with a wire removed the uses of its names are refused (W2001), a wire naming something that is not there is E1145 and E1146, and a rule that admits nothing is E2205.

## Expected
`neojac docs apps/plugins`, "What a plugin imports": "`neojac check` in the plugin's own directory holds it to all of this, with no app around it."

## Workaround
`neojac check <module>.jac` in the package's directory, for a module that imports the others (`neojac check keyring.jac` in `plugins/linkauth`); the milestone checklist runs it. `neojac check` in `app/` and `neojac test .` in the package as before (`WORKAROUND(GAP-056)` in each plugin's and library's `jac.toml`).

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: resolved. neojac check exits 0 in each of the four package directories of the repo; the four marker comments are removed. On the ported app: parity 213/214 (the one is GAP-045), guard 46/46
