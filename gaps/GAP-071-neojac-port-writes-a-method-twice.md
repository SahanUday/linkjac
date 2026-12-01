---
id: GAP-071
title: neojac port writes a method twice for a JavaScript class that rebinds it with this.m = this.m.bind(this), and refuses its own output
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
code: E0077
---

## Symptom
A JavaScript class whose constructor does `this.go = this.go.bind(this)` for its own method `go` ends `neojac port` with `internal error: port wrote Jac for x.js that neojac refuses` after E0077 `'go' is already declared in C`. linkding's `bookmarks/frontend/utils/focus.js` does this.

## Repro
```sh
neojac --version                                   # neojac 0.5.7
printf 'export class C {\n  constructor() {\n    this.go = this.go.bind(this);\n  }\n  go() {}\n}\n' > x.js
neojac port --check x.js
```

## Expected
The class ported, or refused with E4001 or E4005 (`neojac docs toolchain/port`, "What is refused"); the message itself says this is a defect in port.

## Workaround
None.

## Cause
Guess: the assigned property becomes a field beside the method of the same name.

<!-- ## Rechecks: made by `python3 tools/gaps.py recheck`, one line each. `fixed-in` is set by it; `introduced-in` is for kind regression. -->

## Rechecks
- 2026-12-01 neojac 0.5.7: still-open. repro run when logged: E0077 and port's internal error
