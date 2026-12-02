---
id: GAP-076
title: A test block cannot make or read a File: RuntimeError, so no unit test can cover code that keeps one
kind: limitation
severity: minor
status: worked-around
area: test
milestone: M5
found: 2026-12-02
neojac: 0.5.7
fixed-in:
introduced-in:
command: neojac test -j 2
code:
---

## Symptom
A `test` block that makes a `File` (`File(b"abc", "text/plain")`) or reads one fails with `RuntimeError: a File's bytes are kept by an app that serves: this program is none, so it makes and reads no File`. The same code works in the served app (favicon and snapshot checks, 2026-12-02). So code that keeps a `File` has no unit test: not even a node with a required `File` field can be made in a test.

## Repro
A scratch project with `jac.toml` (`[fmt] notes = true`), `archwire.jac` (layer `domain { keeper; }`, space `api: native { keeper; }`), `keeper.jac` (`node Photo { has image: File; }` and `def make_photo -> Photo;`), `impl/keeper.impl.jac` (`impl make_photo -> Photo { return root ++> Photo(image=File(b"abc", "text/plain")); }`) and `keeper.test.jac`:

```jac
test "a photo holds a file" {
    p = make_photo();
    assert p.image.size == 3;
}
```

```sh
neojac --version   # neojac 0.5.7 (linux-x86_64, 0abfada6e8aa)
neojac check       # clean
neojac test -j 2   # 0 passed, 1 failed: RuntimeError, "this program is none"
```

## Expected
`neojac docs apps/files`, "In a space": a native space "of a serving app" makes and reads a `File`; "a program that is no app's ... making or reading one is a `RuntimeError`". A test runner is such a program, but neither that page nor `neojac docs toolchain/test` says so or says how a test may use a `File`. Expected either a test runner that keeps files in its own directory (`NEOJAC_TEST_DIR` exists for files a test writes) or a sentence in `toolchain/test` saying `File` cannot be used.

## Workaround
Code that makes a `File` is covered by the parity checks run against the served port (`parity/test_jobs_favicon.py`, `parity/test_jobs_snapshot.py`: bytes served and downloaded equal the fixture's); the unit tests of `keep_favicon`, `find_favicon*` and `complete_snapshot` were cut to what needs no `File`. Marked `WORKAROUND(GAP-076)` in the notes of `favicons` and `assets`.

## Cause
Unknown. Guess: the test runner is built as a program with no server, which the `files` page gives as the case that keeps none.

<!-- ## Rechecks: made by `python3 tools/gaps.py recheck`, one line each. `fixed-in` is set by it; `introduced-in` is for kind regression. -->

## Rechecks
- 2026-12-02 neojac 0.5.7: still-open. repro run when logged
