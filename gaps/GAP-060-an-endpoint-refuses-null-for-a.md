---
id: GAP-060
title: An endpoint refuses null for a str | None or list | None argument or field, though int | None and bool | None take it
kind: bug
severity: major
status: resolved
area: compiler
milestone: M6
found: 2026-11-30
neojac: 0.4.0
command: curl -X POST /__jac/call/server/main/str_bare -d '{"args":{"v":null}}'
code:
fixed-in: 0.5.7
---

## Symptom
A request whose argument is JSON `null` is refused when the parameter's type is `str | None` (`None | str` too) or `list[str] | None`: `{"ok": false, "kind": "rejected", "detail": "str_bare: .v: expected a str, got None"}`. A default does not change it (`= None` or `= "d"`), and an object field `str | None` refuses it too (`.v.text: expected a str, got None`). `int | None` and `bool | None` take `null`. With `= None`, leaving the argument out gives `None`; `null` is still refused. The build and `neojac check` are clean. Found 2026-11-30 when the REST bridge passed `null` for a request body that is not text.

## Repro
```sh
neojac --version                      # neojac 0.4.0 (linux-x86_64, bdb6b2746f64)
mkdir gap060 && cd gap060 && mkdir impl
printf '[project]\nname = "gap060"\n\n[check.lint]\nignore = ["strip-comments", "strip-docstrings"]\n' > jac.toml
printf 'graph spaces {\n    space server: native { main; }\n\n    app api { run server; }\n}\n\ngraph layers {\n    """All of it."""\n    layer all { main; }\n}\n' > archwire.jac
printf '"""Endpoints that take an argument that may be None."""\n\nobj Box {\n    has text: str | None;\n}\n' > main.jac
: > impl/main.impl.jac
endpoint() { # name, parameter, body
  printf '\ndef:pub %s(%s) -> str;\n' "$1" "$2" >> main.jac
  printf 'impl %s(%s) -> str {\n    return str(%s);\n}\n\n' "$1" "$2" "$3" >> impl/main.impl.jac
}
endpoint str_bare 'v: str | None' v
endpoint str_none_default 'v: str | None = None' v
endpoint str_text_default 'v: str | None = "d"' v
endpoint none_first 'v: None | str' v
endpoint list_bare 'v: list[str] | None' v
endpoint boxed 'v: Box' v.text
endpoint int_bare 'v: int | None' v
endpoint bool_bare 'v: bool | None' v
neojac check && neojac build api
JAC_API_DATA=$PWD/data JAC_API_LISTEN=127.0.0.1:8021 ./dist/api-linux-x86_64 & sleep 2
ask() { echo "$1 $2 -> $(curl -s -X POST http://127.0.0.1:8021/__jac/call/server/main/$1 -d "$2")"; }
for f in str_bare str_none_default str_text_default none_first list_bare int_bare bool_bare; do ask $f '{"args":{"v":null}}'; done
ask boxed '{"args":{"v":{"text":null}}}'
ask str_bare '{"args":{}}'
ask str_none_default '{"args":{}}'
kill %1
```

Run 2026-12-01 from this block (and the same on 2026-11-30):

| Call | `null` | left out |
|---|---|---|
| `str_bare` (`str \| None`) | refused | refused (missing field) |
| `str_none_default` (`= None`) | refused | `None` |
| `str_text_default` (`= "d"`) | refused | not run |
| `none_first` (`None \| str`) | refused | not run |
| `list_bare` (`list[str] \| None`) | refused | not run |
| `boxed` (an object field `str \| None`) | refused | not run |
| `int_bare` | taken, `None` | not run |
| `bool_bare` | taken, `None` | not run |

Not run: other optional types (`float`, `dict`, an `obj`), results (rather than arguments) that are `None`, and a call from a native or browser space.

## Expected
`neojac docs apps/crossings` ("What crosses, and in what form"): `None` crosses as itself, a union of several types besides `None` is refused (so one type or `None` is not), and decoding refuses "a value of the wrong JSON type". `null` is the JSON of `None`, so it should be taken wherever the declared type allows `None`.

## Workaround
The REST bridge leaves the argument out when there is no text to send, and the endpoints declare `body: str | None = None` (`WORKAROUND(GAP-060)` in `plugins/rest_bridge/impl/bridge.impl.jac` and `app/rest.jac`).

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: resolved. scratch app takes null for every optional type tried; the bridge now sends body null; app and plugin tests pass. On the ported app: parity 213/214 (the one is GAP-045), guard 46/46
