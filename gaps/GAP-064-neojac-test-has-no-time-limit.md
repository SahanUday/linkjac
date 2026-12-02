---
id: GAP-064
title: neojac test has no time limit and names no test while one runs, so a test that never ends leaves a silent run
kind: ergonomics
severity: minor
status: open
area: test
milestone: M6
found: 2026-12-01
neojac: 0.4.0
command: neojac test (in plugins/linkauth)
code:
---

## Symptom
A test that never ends (here a deadlock, GAP-063) keeps `neojac test` running with nothing printed after the header line: no name of the test or module that is still running, and no time limit. One run sat for four hours (the machine's clock; part of it may have been sleep) before it was noticed and killed. After that run was stopped, the runner process under `.jac/test/<platform>/` was still running and had to be killed. The test was found by running each name alone with `-k` under `timeout`.

## Repro
```sh
neojac --version                      # neojac 0.4.0 (linux-x86_64, bdb6b2746f64)
mkdir gap064 && cd gap064
printf '[project]\nname = "gap064"\narchwire = false\n\n[check.lint]\nignore = ["strip-comments", "strip-docstrings"]\n\n[test]\ndirectories = ["."]\n' > jac.toml
printf '"""Never ends."""\n\nimport time;\n\ntest "quick" {\n    assert True;\n}\n\ntest "forever" {\n    while True {\n        time.sleep(1.0);\n    }\n}\n' > forever.jac
timeout 120 neojac test; echo $?
neojac help test                      # no option for a time limit
```

Run 2026-12-01 under `timeout 60`: exit 124; the header line (`neojac test: 1 module with tests, 1 to build, on linux-x86_64`) was all that was printed, the passing test `quick` among what was not.

## Expected
`neojac help test` and `neojac docs toolchain/test` give no time limit. A runner would be expected to have one (an option, or a default), and to say which test it is waiting for.

## Workaround
Run the tests under `timeout`, and find the one that hangs with `-k`.

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: still-open. a test that never ends: timeout 90 neojac test, exit 124, only the header line printed, the passing test not shown
