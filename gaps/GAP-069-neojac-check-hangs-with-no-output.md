---
id: GAP-069
title: neojac check hangs with no output when a plugin's archwire.jac has a syntax error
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
`neojac check` printed nothing and did not end, on 2 of 2 first runs of two fresh copies of the project: one stopped after 10 minutes, one by `timeout 240` with an empty cache. In the first, the processes were looked at: `neojac check api --space site`, started by `neojac check api`, waited for a write lock (`/proc/locks`) on a `claims/wiring-*` file in the build cache that its parent `neojac check api` held, at about 1 to 2 percent CPU. Later runs of the first copy ended and printed the E0164 errors.

## Repro
Run from this repository; the commit still holds the 0.4.0 sources. The edits fix the app's own wiring and leave the docstrings in the two plugins' `archwire.jac`. A smaller project (one app with two spaces and a library with a docstring in its `archwire.jac`) printed its errors and did not hang, so no smaller repro is known.

```sh
neojac --version                    # neojac 0.5.7
S=~/.claude-scratch/linkjac/hang; mkdir -p $S
git clone -q . $S/copy && cd $S/copy && git checkout -q 03ca556
python3 - <<'PY'
import re, pathlib
a = pathlib.Path("app/archwire.jac")
a.write_text(re.sub(r'^[ \t]*""".*?"""[ \t]*\n', '', a.read_text(), flags=re.M|re.S))
for p in pathlib.Path(".").rglob("*.jac"):
    t = p.read_text(); n = re.sub(r':protect\b', ':prot', t)
    if n != t: p.write_text(n)
for p in pathlib.Path(".").rglob("jac.toml"):
    t = p.read_text().replace('ignore = ["strip-comments", "strip-docstrings"]\n', '')
    if "linkauth" in str(p): t = t.replace("interface_ver = 1", "interface_ver = 4")
    if "rest_bridge" in str(p): t = t.replace("interface_ver = 1", "interface_ver = 2")
    p.write_text(t)
PY
cd app && NEOJAC_CACHE_DIR=$S/cache timeout 240 neojac check; echo $?    # 124, no output
```

## Expected
The command ends and reports the syntax errors, as it does on a later run (E2093 and E0164 at the plugin's `archwire.jac`; `neojac docs E2093`). Not tried on 0.4.0, where a docstring in `archwire.jac` was accepted.

## Workaround
None. The wiring errors that lead to it are fixed in the version bump, and no code carries a marker.

## Cause
Guess: the parent holds the cache claim on the wiring while the child it started needs the same claim, when a package's wiring fails and nothing has been cached for it.

<!-- ## Rechecks: made by `python3 tools/gaps.py recheck`, one line each. `fixed-in` is set by it; `introduced-in` is for kind regression. -->
