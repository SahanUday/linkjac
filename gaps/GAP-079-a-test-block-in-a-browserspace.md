---
id: GAP-079
title: A test block in a browser-space module does not build: E1145 module '@jac/runtime' has no 'navigate'
kind: limitation
severity: minor
status: worked-around
area: test
milestone: M4
found: 2026-12-02
neojac: 0.5.7
fixed-in:
introduced-in:
command:
code:
---

## Symptom
A `test` block in a file that sits next to a browser-space module (`app/ui/bookmark_list.jac`, which imports `@jac/runtime`) makes the test runner fail to build: `ui/site_nav.jac:1:40: error[E1145]: module '@jac/runtime' has no 'navigate'`, `ui/bookmark_list.jac: the test runner failed to build`. `neojac check` of the same project is clean. No module under `app/ui/` has a test for this reason, so their pure functions (`list_address`, `tag_query`) have none.

## Repro
```sh
neojac --version
cd app
printf 'test "x" {\n    assert tag_query("", "a") == "#a";\n}\n' > ui/bookmark_list.test.jac
neojac check
neojac test -k query -j 2
```
Run 2026-12-02: `check` clean, `test` ends with `FAILED ui/bookmark_list.jac (did not build)` and the E1145 above (the other modules' tests pass: `4 passed, 81 deselected; 3 of 4 modules passed`).

## Expected
A test of a pure function in a page module runs, or `neojac docs` says tests of browser-space modules are not supported. `neojac docs search "test block"` was not read for such a statement (not checked further).

## Workaround
The behaviour is covered by parity checks in a browser (`parity/test_ui_search_preferences.py`). WORKAROUND(GAP-079) is in `app/ui/notes/bookmark_list.md` under `tag_query`.

## Cause
Unknown.

<!-- ## Rechecks: made by `python3 tools/gaps.py recheck`, one line each. `fixed-in` is set by it; `introduced-in` is for kind regression. -->
