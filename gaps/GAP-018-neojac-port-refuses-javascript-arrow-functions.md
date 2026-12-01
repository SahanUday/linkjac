---
id: GAP-018
title: neojac port refuses JavaScript arrow functions
kind: limitation
severity: minor
status: resolved
area: port
milestone: M0
found: 2026-11-23
neojac: 0.4.0
command: neojac port --check arrow.js
code: E4001
fixed-in: 0.5.7
---

## Symptom
`xs.map((x) => x * 2)` raises `port does not translate JavaScript's `arrow function` yet`. 44 in linkding's frontend.

## Repro
```sh
neojac --version
neojac port --check js/arrow.js
```

`js/arrow.js`:

```js
export function double(xs) {
  return xs.map((x) => x * 2);
}
```

## Expected
Documented by omission. `neojac docs interop/port-javascript`, section "What is refused": "Anything not in the table is refused with E4001, and nothing is written for the file". The JavaScript mapping table in that page has no row for an arrow function, and `neojac docs E4001` says the same. The page does not name this construct. linkding uses it in the frontend in `bookmarks/frontend/` (Lit web components, Turbo); those files cannot be ported.

## Workaround
None needed in M0. The affected units are written by hand in Jac in later milestones; each use will carry `WORKAROUND(GAP-nnn)` if this construct had to be rewritten.

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: resolved. neojac port --check and neojac port exit 0 on arrow.js. Accepted by port; ported output compiled, not run against the original.
