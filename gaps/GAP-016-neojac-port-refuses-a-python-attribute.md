---
id: GAP-016
title: neojac port refuses a Python attribute that __init__ does not always bind
kind: limitation
severity: minor
status: resolved
area: port
milestone: M0
found: 2026-11-23
neojac: 0.4.0
command: neojac port --check init_partial.py
code: E4005
fixed-in: 0.5.7
---

## Symptom
`self.n` bound only under `if` in `__init__` raises `port writes no Jac yet that keeps the meaning of the attribute 'n', which `__init__` does not always bind: a Jac object has exactly the fields its class declares`. 93 in linkding's `bookmarks/`.

## Repro
```sh
neojac --version
neojac port --check py/init_partial.py
```

`py/init_partial.py`:

```python
class Counter:
    def __init__(self, start: int):
        if start > 0:
            self.n = start

    def get(self) -> int:
        return self.n
```

## Expected
Documented. `neojac docs interop/port-python`, section "What is refused", lists: "**An attribute a method binds that `__init__` does not always bind.**", and `neojac docs E4005` explains the code (the default-value example there is the one in GAP-017). It is a stated limitation of the port, not a defect; recorded because linkding hits it (93 sites in `bookmarks/`).

## Workaround
None needed in M0. The affected units are written by hand in Jac in later milestones; each use will carry `WORKAROUND(GAP-nnn)` if this construct had to be rewritten.

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: resolved. neojac port --check and neojac port both exit 0 on init_partial.py and write the Jac; interop/port-python's table lists it. Accepted by port; ported output compiled, not run against the original.
