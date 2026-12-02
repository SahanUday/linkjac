---
id: GAP-069
title: neojac check hangs when a package's archwire.jac has a syntax error and the app serves a browser space
kind: regression
severity: minor
status: open
area: cli
milestone: M8
found: 2026-12-01
neojac: 0.5.7
fixed-in:
introduced-in: 0.5.7
command: neojac check
code:
---

## Symptom
`neojac check` does not end when a library or a plugin the app declares has a syntax error in its `archwire.jac`, the app serves a browser space, and the build cache is new. The small project below prints the package's E0164 and E2093 and then stays until it is stopped, on each of 3 runs with one cache. The first two runs on a copy of this project printed nothing. In one, `neojac check api --space site`, started by `neojac check api`, waited for a write lock (`/proc/locks`) on a `claims/wiring-*` file in the build cache that its parent held, at about 1 to 2 percent CPU, and was stopped after 10 minutes.

## Repro
```sh
neojac --version                                   # neojac 0.5.7
S=~/.claude-scratch/linkjac/hang; rm -rf $S; mkdir -p $S/app/pages $S/lib; cd $S
printf '[project]\nname = "lib"\nkind = "library"\nversion = "0.1.0"\n' > lib/jac.toml
printf 'graph layers {\n    """Words."""\n    layer words { words; }\n}\n' > lib/archwire.jac
printf 'def:pub hello -> str {\n    return "hi";\n}\n' > lib/words.jac
cd app
printf '[project]\nname = "app"\n\n[packages]\nlib = { path = "../lib" }\n' > jac.toml
printf 'graph layers {\n    layer service { svc; }\n    layer pages { pages.*; }\n}\n\ngraph spaces {\n    space api: native { svc; }\n    space site: browser { pages.*; }\n    app api { run api; serve site; }\n}\n' > archwire.jac
printf 'import from lib.words { hello }\n\ndef:pub greet -> str {\n    return hello();\n}\n' > svc.jac
printf 'def:pub page -> JsxElement {\n    return <p>hi</p>;\n}\n' > pages/index.jac
NEOJAC_CACHE_DIR=$S/cache timeout 40 neojac check; echo $?    # four errors, then 124
```

## Expected
The command ends with the errors and status 1, as it does for the same project without the browser space (`space site` and `serve site` taken out: ends in 5 seconds) and for the same mistake in the app's own `archwire.jac` (`neojac docs E2093`). Not tried on 0.4.0, where a docstring in `archwire.jac` was accepted.

## Workaround
None needed once the wiring parses; no code carries a marker.

## Cause
Guess: the parent holds the cache claim on the wiring while the child it started for the browser space needs the same claim, when the wiring fails and nothing has been cached for it. Seen too: with the machine's default cache, already used by earlier runs, a project of the same shape ended.

<!-- ## Rechecks: made by `python3 tools/gaps.py recheck`, one line each. `fixed-in` is set by it; `introduced-in` is for kind regression. -->

## Rechecks
- 2026-12-01 neojac 0.5.7: still-open. repro run when logged: with an empty cache the check printed the library's E0164 and E2093 and was stopped by timeout (124)
