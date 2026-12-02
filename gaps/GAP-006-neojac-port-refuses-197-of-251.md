---
id: GAP-006
title: neojac port refuses 197 of 251 linkding sources, including models, queries, API routes and serializers
kind: limitation
severity: major
status: open
area: port
milestone: M0
found: 2026-11-23
neojac: 0.4.0
command: neojac port --check bookmarks
code: E4001
---

## Symptom
On a copy of linkding's `bookmarks/` (251 .py and .js files outside `static/`), `neojac port --check bookmarks` ended with `197 sources refused, nothing written for them`: 1496 E4001 and 394 E4005 diagnostics. The 54 files that raise no error are mostly `__init__.py` files and small modules (`services/bundles.py`, `services/exporter.py`, `services/wayback.py`, `tasks.py`, `urls.py`, `settings/base.py`). `models.py` (571 lines, 204 errors), `queries.py`, `api/routes.py`, `api/serializers.py` and the rest of the data and API code are refused whole. A file ports whole or not at all, so no part of a refused file is written. Output was saved in `~/.claude-scratch/linkjac/port-check-bookmarks.log` (log lost; excerpt from a re-run below).

On 0.5.7 (2026-12-01): `neojac port --check bookmarks` on a fresh copy ends after 9 seconds with an internal error and reports no source (GAP-070). Run on each entry of `bookmarks/` by itself, admin, api, forms, models, queries, services, views, the tests and most others are still refused; `frontend/utils/focus.js` hits a second internal error (GAP-071). The refusals were not counted again.

## Repro
```sh
neojac --version
cd ~/.claude-scratch/linkjac/linkding-m0   # copy of reference/linkding at 27b7303
neojac port --check bookmarks > ../port-check-bookmarks.log 2>&1
tail -3 ../port-check-bookmarks.log
grep -E 'error\[' ../port-check-bookmarks.log | sed -E 's/^[^ ]+ //' | sort | uniq -c | sort -rn | head
```

## Expected
Documented. `neojac docs toolchain/port`, section "What is refused": "A file ports whole or not at all. Port reports every construct it refuses ... writes nothing for that file". `neojac port --check` "lists what stands between it and a port" (same section). So 197 refused files is the documented behaviour applied to linkding; the per-construct gaps (GAP-007 to GAP-023) say what blocks each.

## Workaround
The port-unit step "port what it can" gives nothing for models, queries or the API. Those units are designed by hand in Jac in M1 and M2.

## Cause
Unknown.

## Excerpt of a re-run (2026-12-01, the original log being lost)
Same neojac and the same linkding commit, on a new copy without `static/`, under a 7 GB cap (GAP-067): exit 1, the counts above again.

```
197 sources refused, nothing written for them
`neojac docs port` says what port translates and what it refuses.
   1496 error[E4001]
    394 error[E4005]
    397 error[E4001]: port does not translate a class's own attribute (Python's Assign) yet
    229 error[E4001]: port does not translate Python's `with` yet
    220 error[E4001]: port does not translate a Python decorator yet
     67 error[E4001]: port does not translate Python's `try` yet
     52 error[E4001]: port does not translate Python's `super()` yet
     48 error[E4001]: port does not translate a class's own attribute (Python's AnnAssign) yet
     47 error[E4001]: port does not translate JavaScript's `import` yet
     44 error[E4001]: port does not translate Python's `*args`, `**kwargs`, keyword-only and positional-only parameters yet
     44 error[E4001]: port does not translate JavaScript's `arrow function` yet
     38 error[E4001]: port does not translate an object literal that is not typed as a table of one value type (`Record<string, T>`) yet
```

The first two lines are the end of the output; the rest are counts made from it (by code, then the ten most frequent messages).

## M5 units (2026-11-23, run after the work, on copies in `~/.claude-scratch/linkjac/m5/src`)
`neojac port --check` on `website_loader.py`, `favicon_loader.py`, `http_client.py`, `assets.py`, `tasks.py` and `singlefile.py` of `bookmarks/services/`: 6 of 6 refused, 61 E4001 lines: `try` 18, decorator 16, a class's own attribute 9 (7 AnnAssign, 2 Assign), `with` 6, `**` argument 4, `*args`/`**kwargs`/keyword-only 4, `super()` 3, function inside a function 2, class decorator 2, a method whose first parameter is not `self` 1. All but "`**` argument" and "function inside a function" fall under GAP-007 to GAP-012 already; those two are counted here only. Nothing of these units came from `port`; the Jac was written by hand (CLAUDE.md asks for the check before the work: it was run after, for these).

Re-run 2026-12-01 on new copies of the six files (the M5 copies are gone): `6 sources refused, nothing written for them`, 65 E4001 and 16 E4005. The counts by kind are the ones listed above; they add up to 65, so the total of 61 written on 2026-11-23 was wrong.

```
     18 error[E4001]: port does not translate Python's `try` yet
     16 error[E4001]: port does not translate a Python decorator yet
      7 error[E4001]: port does not translate a class's own attribute (Python's AnnAssign) yet
      6 error[E4001]: port does not translate Python's `with` yet
      4 error[E4001]: port does not translate a Python `**` argument yet
      4 error[E4001]: port does not translate Python's `*args`, `**kwargs`, keyword-only and positional-only parameters yet
      3 error[E4001]: port does not translate Python's `super()` yet
      2 error[E4001]: port does not translate a class's own attribute (Python's Assign) yet
      2 error[E4001]: port does not translate a Python function inside a function yet
      2 error[E4001]: port does not translate a Python class decorator yet
      1 error[E4001]: port does not translate a Python method whose first parameter is not `self` yet
```

## Rechecks
- 2026-12-01 neojac 0.5.7: changed. port --check bookmarks now ends with an internal error and no report (GAP-070, GAP-071); run part by part, every part with logic is still refused, __init__.py, templates, api.js, dev.js, shortcuts.js would port
