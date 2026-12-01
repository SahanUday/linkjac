---
id: GAP-070
title: neojac port of a directory ends with an internal error, and reports nothing, over a side-effect import of a file ported with it
kind: bug
severity: minor
status: open
area: port
milestone: M8
found: 2026-12-01
neojac: 0.5.7
fixed-in:
introduced-in:
command: neojac port
code: E0003
---

## Symptom
`neojac port --check` over a directory in which one JavaScript file imports another for its effect (`import "./other.js";`) ends with `internal error: port wrote Jac that does not parse (E0003 at line 1: expected a module name, found '.')` and says nothing of any source. Found by running it over a copy of linkding's `bookmarks/`: the whole run of 251 sources ended so, on the `frontend` directory.

## Repro
```sh
neojac --version                                   # neojac 0.5.7
mkdir -p t && cd t
printf 'import "./other.js";\n' > main.js
printf 'export function f() {\n  return 1;\n}\n' > other.js
neojac port --check .
```

## Expected
The two files ported, or one refused with a diagnostic and the rest reported. `neojac docs interop/port-javascript` lists `import "pkg";` among what ports, and `neojac docs toolchain/port` says port refuses what it does not translate.

## Workaround
None.

## Cause
Unknown.

<!-- ## Rechecks: made by `python3 tools/gaps.py recheck`, one line each. `fixed-in` is set by it; `introduced-in` is for kind regression. -->

## Rechecks
- 2026-12-01 neojac 0.5.7: still-open. repro run when logged: internal error E0003, no per-source report
