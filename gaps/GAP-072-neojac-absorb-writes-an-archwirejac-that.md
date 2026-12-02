---
id: GAP-072
title: neojac absorb writes an archwire.jac that fails to check for a directory holding both package.json and pyproject.toml
kind: bug
severity: minor
status: open
area: absorb
milestone: M8
found: 2026-12-01
neojac: 0.5.7
fixed-in:
introduced-in:
command: neojac absorb
code: E2237
---

## Symptom
In a directory with a `package.json` and a `pyproject.toml`, `neojac absorb` writes `archwire.jac` with `space x: node { "."; }` and exits 1 on its own E2237: `space 'x' holds the Python project ".", and it is a node space`. linkding's checkout is such a directory.

## Repro
```sh
neojac --version                                   # neojac 0.5.7
mkdir -p t && cd t
printf '{"name":"x","version":"1.0.0"}\n' > package.json
printf '[project]\nname = "x"\nversion = "0.1.0"\n' > pyproject.toml
neojac absorb
```

## Expected
An archwire that checks, or an open item that says what a person must declare: `neojac docs toolchain/packages`, "Taking in a repository: neojac absorb", says absorb writes the project's wires, and `neojac docs E2237` that a Python project is a cpython space's.

## Workaround
None.

## Cause
Unknown.

<!-- ## Rechecks: made by `python3 tools/gaps.py recheck`, one line each. `fixed-in` is set by it; `introduced-in` is for kind regression. -->

## Rechecks
- 2026-12-01 neojac 0.5.7: still-open. repro run when logged: absorb exit 1 with E2237 on the archwire it wrote
