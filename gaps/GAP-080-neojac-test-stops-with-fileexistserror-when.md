---
id: GAP-080
title: neojac test stops with FileExistsError when a module becomes a package of the same name
kind: bug
severity: minor
status: open
area: toolchain
milestone: M8
found: 2026-12-03
neojac: 0.5.7
fixed-in:
introduced-in:
command: neojac test
code:
---

## Symptom
After `neojac test` had run on a module `search.jac`, the module was moved into a package `search/` (as `search/query.jac`). The next `neojac test` stopped with a Python traceback ending `FileExistsError: [Errno 17] File exists: '.jac/test/linux-x86_64/search'` and ran no test. Found 2026-12-03 in `app/` while moving modules into packages; it did not happen for `netscape_parse` and the others, whose new package name differs from every old module name.

## Repro
Run 2026-12-03 in a scratch project (`jac.toml` with `[fmt] notes = true` and `[test] directories = ["."]`, an `archwire.jac` with `layer all { *; }`).

```sh
neojac --version                      # neojac 0.5.7 (linux-x86_64, 0abfada6e8aa)
printf 'def one -> int;\n' > search.jac
mkdir impl notes
printf 'impl one -> int {\n    return 1;\n}\n' > impl/search.impl.jac
printf '# search\n\nOne.\n' > notes/search.md
printf 'test "one" {\n    assert one() == 1;\n}\n' > search.test.jac
neojac test                           # 1 passed; 1 of 1 module passed
mkdir -p search/impl search/notes search/test
mv search.jac search/query.jac
mv impl/search.impl.jac search/impl/query.impl.jac
printf '# query\n\nOne.\n' > search/notes/query.md
mv search.test.jac search/test/query.test.jac
rm -r impl notes
neojac test                           # FileExistsError: ... .jac/test/linux-x86_64/search
ls .jac/test/linux-x86_64/            # search (the old module's binary), search.build.log, search.tests, search.times
```

## Expected
The test run builds the package `search` in a fresh place, or replaces the stale output of the old module `search`. `neojac docs toolchain/projects` ("What neojac writes") says what neojac keeps in `.jac/` but not that it must be emptied when a module's name becomes a package's.

## Workaround
Delete `.jac/test` (ignored build output, rebuilt by the next run) after moving a module into a package of its own name. Nothing in the code carries it, so there is no marker.

## Cause
Unknown.

<!-- ## Rechecks: made by `python3 tools/gaps.py recheck`, one line each. `fixed-in` is set by it; `introduced-in` is for kind regression. -->
