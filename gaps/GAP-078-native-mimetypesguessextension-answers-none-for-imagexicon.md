---
id: GAP-078
title: Native mimetypes.guess_extension answers None for image/x-icon, where CPython's linkding registers .ico
kind: limitation
severity: nit
status: worked-around
area: other
milestone: M4
found: 2026-12-02
neojac: 0.5.7
fixed-in:
introduced-in:
command:
code:
---

## Symptom
In a test block, `mimetypes.guess_extension("image/x-icon")` is `None`. linkding registers `.ico` for that type because "not included in the default mimetypes" of its image (`bookmarks/services/favicon_loader.py`); the native module has the same hole. A favicon sent as `image/x-icon` was named `<site>None` and served as `application/octet-stream` instead of `<site>.ico`.

## Repro
```sh
neojac --version
# in a test block of any module that imports mimetypes:
#   assert mimetypes.guess_extension("image/x-icon") == ".ico"
neojac test -k <name> -j 2
```
Run 2026-12-02: the assert fails. `image/jpeg` gives `.jpg`. After `mimetypes.add_type("image/x-icon", ".ico")` it holds.

## Expected
`neojac docs library/stdlib` lists `mimetypes` as "Nearly complete" and names `guess_extension`; it does not say which types are known.

## Workaround
`add_type` once at load, as linkding does. WORKAROUND(GAP-078) is in `app/notes/favicons.md` under `icon_type_registered`.

## Cause
Unknown.

<!-- ## Rechecks: made by `python3 tools/gaps.py recheck`, one line each. `fixed-in` is set by it; `introduced-in` is for kind regression. -->
