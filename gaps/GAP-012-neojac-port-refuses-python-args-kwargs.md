---
id: GAP-012
title: neojac port refuses Python *args, **kwargs and ** spreads
kind: limitation
severity: minor
status: resolved
area: port
milestone: M0
found: 2026-11-23
neojac: 0.4.0
command: neojac port --check varargs.py
code: E4001
fixed-in: 0.5.7
---

## Symptom
`def call(*args, **kwargs)` raises `port does not translate Python's `*args`, `**kwargs`, keyword-only and positional-only parameters yet`. `{**a, **b}` raises `a Python `**` item of a dict`. A `**` or `*` argument at a call raises its own E4001. 44 parameter lists, 14 dict items, 20 `**` arguments and 10 `*` arguments in linkding's `bookmarks/`.

## Repro
```sh
neojac --version
neojac port --check py/varargs.py
neojac port --check py/dict_spread.py
```

`py/varargs.py`:

```python
def call(*args, **kwargs):
    return len(args) + len(kwargs)
```

`py/dict_spread.py`:

```python
def merge(a: dict[str, int], b: dict[str, int]) -> dict[str, int]:
    return {**a, **b}
```

## Expected
Documented by omission. `neojac docs interop/port-python`, section "What is refused": "Anything not in the table is refused with E4001, and nothing is written for the file". The Python mapping table in that page has no row for `*args`, `**kwargs` or `**` spreads, and `neojac docs E4001` says the same. The page does not name this construct. linkding uses it in `bookmarks/` (counts in Symptom; locations not tallied); those files cannot be ported.

## Workaround
None needed in M0. The affected units are written by hand in Jac in later milestones; each use will carry `WORKAROUND(GAP-nnn)` if this construct had to be rewritten.

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: resolved. neojac port --check and neojac port both exit 0 on varargs.py and dict_spread.py and write the Jac; interop/port-python's table lists it. Accepted by port; ported output compiled, not run against the original.
