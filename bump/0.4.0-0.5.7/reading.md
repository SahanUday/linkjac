# Reading of 0.5.7 against the gaps

From the `release-reader` agent: the 0.5.7 doc pages and `commits.md` subjects only, nothing run. **Every line is a guess; a repro decides.**

LR = likely resolved, MBD = may behave differently, UC = unchanged, UNK = unknown. W = the gap has a `WORKAROUND` marker. There is no GAP-001.

Counts: LR 24, UC 30, MBD 6, UNK 7 (67 gaps).

| Gap | Verdict | Evidence |
|---|---|---|
| GAP-002 | LR | toolchain/packages "Taking in a repository: neojac absorb": no jac.toml, "absorb makes the file"; `--tree` removed |
| GAP-003 | LR | same section: pyproject.toml gives `[pypi."<dir>"]`, uv.lock pins go into jac.lock; 385265d, 803b353 |
| GAP-004 | UC | port pages silent on the download; interop/npm's TypeScript fetch note was already in 0.4.0 |
| GAP-005 | UC | reference/commands: `docs section <heading>` still prints a section's pages |
| GAP-006 | MBD | interop/port-python and port-javascript tables far wider; the refusal count needs a rerun |
| GAP-007 | LR | port-python table: `with a() as x, b()` |
| GAP-008 | LR | port-python table: `@d` on a def, `@staticmethod`, `@property` |
| GAP-009 | LR | port-python table: `try/except/else/finally` |
| GAP-010 | MBD | port-python class row: `super()` named only for "a class Python makes"; the repro's base is a file class |
| GAP-011 | LR | port-python class row: imported base, plain assignments become `static has`; the baseless `class Meta` repro is not clearly covered |
| GAP-012 | LR | port-python table: `*args`, `**kw`, spreads |
| GAP-013 | LR | port-python table: `lambda`, def in a function |
| GAP-014 | LR | port-python table: bytes literal, `del` |
| GAP-015 | LR | port-python table: a name bound by module code becomes `glob x: any;` assigned in `with entry` |
| GAP-016 | LR | port-python class row: an attribute `__init__` does not always bind gives a Python-made class (cpython space) |
| GAP-017 | LR | port-python: non-constant default kept; refused only for a function made in a loop; 1dec090 |
| GAP-018 | LR | port-javascript table: arrow functions become `lambda`/`def` |
| GAP-019 | LR | port-javascript table: `import { a, b as c } from "pkg"` and other forms |
| GAP-020 | LR | port-javascript table: `class D extends C`, `super`, static members (type parameters not checked) |
| GAP-021 | LR | port-javascript table: tagged template "of a function the file declares"; imported tags (lit `html`) not listed |
| GAP-022 | LR | port-javascript intro and table: untyped operations use `js` operators |
| GAP-023 | LR | port-javascript table: "Any other object literal" becomes a JavaScript object |
| GAP-024 | UC | toolchain/port: nothing on templates or CSS |
| GAP-025 | UC | toolchain/test says nothing of a store in tests |
| GAP-026 | LR | toolchain/test "What a run does", language/tests: each test is its own process. W removable |
| GAP-027 | UC | apps/data: accounts.db is the auth plugin's. W stays (the plugin itself breaks) |
| GAP-028 | UC | e11-1: E1146 still omits test annexes. W stays |
| GAP-029 | UNK | nothing on aware datetimes. W: repro |
| GAP-030 | UC | apps/server restspec: GET and POST only. W stays |
| GAP-031 | UC | apps/server restspec: absolute exact path, no parameters. W stays |
| GAP-032 | UC | apps/server: "The function takes no parameters". W stays |
| GAP-033 | UC | restspec gains `Markup` and `headers`, no status. W stays |
| GAP-034 | UC | apps/server: `Authorization: Bearer` only. W stays |
| GAP-035 | UC | apps/stdjac: `allroots()` empty where no one is served |
| GAP-036 | UC | apps/stdjac: the `listen` row does not say nothing else prints the line. W stays |
| GAP-037 | UC | apps/plugins: no wrapping of `http`. W affected by transport interface 2 |
| GAP-038 | UC | toolchain/test: still "failed to build"; `-j` is now shared slots, so remeasure W's `-j 2` |
| GAP-039 | UC | per-space plugins only for store, ui, bundler, as before. W stays |
| GAP-040 | UC | `allroots()` still gives no names. W stays |
| GAP-041 | UC | language/numbers: `int` is 64-bit. W stays |
| GAP-042 | UC | apps/pages examples still inline |
| GAP-043 | LR | apps/crossings: a wired class can be constructed if fields have constant or no defaults, else E2345; c7937ee. W: check `= []` counts |
| GAP-044 | UC | apps/pages "Routes": parameters still follow the file path. W stays |
| GAP-045 | MBD | apps/pages: an unmatched route is 404 (a3d8d79); a missing bookmark under a matching route is still 200 |
| GAP-046 | LR | apps/server "The accounts plugin": `[auth] registration = false`; ff3fd00. W: our plugin must now honour it |
| GAP-047 | UNK | 262add7 compiler lowers JSX itself; no rule on prop/`has` names. W: repro |
| GAP-048 | UC | e11-1 E1146, as GAP-028. W stays |
| GAP-049 | LR | apps/files (new): `File`, `local_files`; d838b6e, 1af21fb. W replaceable; the bridge must serve `/__jac/files` |
| GAP-050 | MBD | apps/plugins: `accountbook` `AccountsAuth` is extendable (df17117) but needs a 17-method `Book`. W rework |
| GAP-051 | UC | apps/plugins: "A plugin reaches stdjac through nothing". W stays |
| GAP-052 | UC | apps/stdjac-server: new `address_checked()` only, no caller name |
| GAP-053 | MBD | apps/pages "A page's own sign-in": `sign_in_with(action, given)`; server code still cannot call. W stays |
| GAP-054 | UC | apps/stdjac-server Auth: `caller` gives `str \| None`; no refusal reason. W stays |
| GAP-055 | UNK | `data_dir()` says nothing of the directory existing. W: repro |
| GAP-056 | LR | toolchain/check "Checking a package"; a599f09. W in four plugin/library jac.toml removable |
| GAP-057 | MBD | a3d8d79: only page routes get the document; `POST` to a real route unstated. W: repro |
| GAP-058 | UC | toolchain/arch: nothing on bound plugins; the repro's `--text` is removed |
| GAP-059 | UC | apps/stdjac-server: `caller(headers)` unchanged. W stays |
| GAP-060 | LR | apps/crossings: "`None` crosses as `null`"; 493930f. W removable |
| GAP-061 | UNK | nothing on hashlib speed |
| GAP-062 | UNK | nothing on `--release` speed |
| GAP-063 | UNK | 7774638 and interop/python-values never mention `flock`. W: repro |
| GAP-064 | UC | toolchain/test: no time limit |
| GAP-065 | UC | apps/pages "Signing in": token in `localStorage` |
| GAP-066 | UC | apps/plugins: settings reach plugins, not app code. W stays |
| GAP-067 | UNK | toolchain/port in-project mode rewritten; nothing on memory |
| GAP-068 | UC | language/by-and-sem: `ByError` has no fields listed. W stays |

## Likely to break the project

1. `:protect` is now E0182; write `:prot` (6916c32, language/access).
2. All 5 `jac.toml` `[check.lint] ignore` are E3059 without `human_mode`; comments and docstrings then fail check, build and test; `[fmt] notes = true` before `fmt --fix` (c07bd91). Docstrings in `archwire.jac` are E2089 (645fcfa).
3. `auth` interface 1 to 4: `linkauth` is E2230; its class must derive `AuthSettings` (E1053) and gain `device`, `device_answer`, `device_session`, `checked`, `mails`, `mail_check`, `check`, `forgot`, `reset` (E1281) (apps/plugins, apps/stdjac-server).
4. `session_seconds` is now an abstraction setting (default one week; `linkauth` declares two weeks; under a plugin table it is E5158).
5. `transport` interface 1 to 2: `rest_bridge` is E2230; `Response` gains `pieces` and `length`; HEAD sends the head only (eb7b138, apps/stdjac "Transport").
6. `[npm.web]` in `app/jac.toml` is the old `[npm.<tree>]` form: it now names the directory `app/web`, and `app/.gitignore` covers only `eco/*` (toolchain/packages).
7. Tests run concurrently, one process each (toolchain/test). `arch --text` is removed (named in 3 skills). `neojac update` and telemetry are new.
8. Pages: unmatched routes are 404, new cache and nosniff headers; the compiler lowers JSX with its own text trimming (262add7): rerun UI and text-sweep parity.
