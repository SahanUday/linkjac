---
id: GAP-073
title: neojac arch draws a Jac library the app declares as a Python package
kind: bug
severity: nit
status: open
area: arch
milestone: M8
found: 2026-12-01
neojac: 0.5.7
fixed-in:
introduced-in:
command: neojac arch
code:
---

## Symptom
In `neojac arch`, a Jac library declared by path in `[packages]` and imported by a module is drawn in a box titled `Python`.

## Repro
```sh
neojac --version                                   # neojac 0.5.7
mkdir -p lib app
printf '[project]\nname = "lib"\nkind = "library"\nversion = "0.1.0"\n' > lib/jac.toml
printf 'graph layers {\n    layer words { words; }\n}\n' > lib/archwire.jac
printf 'def:pub hello -> str {\n    return "hi";\n}\n' > lib/words.jac
cd app
printf '[project]\nname = "app"\n\n[packages]\nlib = { path = "../lib" }\n' > jac.toml
printf 'graph layers {\n    layer service { svc; }\n}\n\ngraph spaces {\n    space api: native { svc; }\n    app api { run api; }\n}\n' > archwire.jac
printf 'import from lib.words { hello }\n\ndef:pub greet -> str {\n    return hello();\n}\n' > svc.jac
neojac arch
```

## Expected
The library under a title of its own, or as another project's: `neojac docs toolchain/arch` describes libraries from outside the project as "the runtime and standard library, npm, Python, C libraries, another project", and nothing in this project is Python.

## Workaround
None.

## Cause
Unknown.

<!-- ## Rechecks: made by `python3 tools/gaps.py recheck`, one line each. `fixed-in` is set by it; `introduced-in` is for kind regression. -->

## Rechecks
- 2026-12-01 neojac 0.5.7: still-open. repro run when logged: the box above svc is titled Python and holds lib
