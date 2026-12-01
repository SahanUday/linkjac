---
id: GAP-008
title: neojac port refuses Python decorators, including @property and @staticmethod
kind: limitation
severity: minor
status: resolved
area: port
milestone: M0
found: 2026-11-23
neojac: 0.4.0
command: neojac port --check decorator.py
code: E4001
fixed-in: 0.5.7
---

## Symptom
A method decorated with `@property` raises `port does not translate a Python decorator yet`. `@staticmethod` raises that and `port does not translate a Python method whose first parameter is not `self` yet`. Class decorators raise their own E4001. 220 decorators, 20 non-self methods and 15 class decorators in linkding's `bookmarks/` (118 in tests; 102 elsewhere, most in `models.py` 19, `templatetags/shared.py` 13, `services/tasks.py` 13, `views/contexts.py` 9).

## Repro
```sh
neojac --version
neojac port --check py/decorator.py
neojac port --check py/static_method.py
```

`py/decorator.py`:

```python
class Box:
    def __init__(self, n: int):
        self.n = n

    @property
    def double(self) -> int:
        return self.n * 2
```

`py/static_method.py`:

```python
class Util:
    @staticmethod
    def one() -> int:
        return 1
```

## Expected
Documented by omission. `neojac docs interop/port-python`, section "What is refused": "Anything not in the table is refused with E4001, and nothing is written for the file". The Python mapping table in that page has no row for decorators, `@property`, `@staticmethod`, or a method whose first parameter is not `self`, and `neojac docs E4001` says the same. The page does not name this construct. linkding uses it in `models.py`, template tags, services and views; those files cannot be ported.

## Workaround
None needed in M0. The affected units are written by hand in Jac in later milestones; each use will carry `WORKAROUND(GAP-nnn)` if this construct had to be rewritten.

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: resolved. neojac port --check and neojac port both exit 0 on decorator.py and static_method.py and write the Jac; interop/port-python's table lists it. Accepted by port; ported output compiled, not run against the original.
