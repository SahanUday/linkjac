---
id: GAP-060
title: An endpoint refuses null for a str | None or list | None argument or field, though int | None and bool | None take it
kind: bug
severity: major
status: worked-around
area: compiler
milestone: M6
found: 2026-11-30
neojac: 0.4.0
command: curl -X POST /__jac/call/server/main/str_bare -d '{"args":{"v":null}}'
code:
---

## Symptom
A request whose argument is JSON `null` is refused when the parameter's type is `str | None` (`None | str` too) or `list[str] | None`: `{"ok": false, "kind": "rejected", "detail": "str_bare: .v: expected a str, got None"}`. A default does not change it (`= None` or `= "d"`), and an object field `str | None` refuses it too (`.v.text: expected a str, got None`). `int | None` and `bool | None` take `null`. With `= None`, leaving the argument out gives `None`; `null` is still refused. The build and `neojac check` are clean. Found 2026-11-30 when the REST bridge passed `null` for a request body that is not text.

## Repro
```sh
neojac --version                      # neojac 0.4.0 (linux-x86_64, bdb6b2746f64)
mkdir gap060 && cd gap060 && mkdir impl
printf '[project]\nname = "gap060"\n\n[check.lint]\nignore = ["strip-comments", "strip-docstrings"]\n' > jac.toml
printf 'graph spaces {\n    space server: native { main; }\n\n    app api { run server; }\n}\n\ngraph layers {\n    """All of it."""\n    layer all { main; }\n}\n' > archwire.jac
printf '"""Optional arguments."""\n\ndef:pub text(v: str | None) -> str;\n\ndef:pub number(v: int | None) -> str;\n' > main.jac
printf 'impl text(v: str | None) -> str {\n    return str(v);\n}\n\nimpl number(v: int | None) -> str {\n    return str(v);\n}\n' > impl/main.impl.jac
neojac check && neojac build api
JAC_API_DATA=$PWD/data JAC_API_LISTEN=127.0.0.1:8021 ./dist/api-linux-x86_64 &
curl -s -X POST http://127.0.0.1:8021/__jac/call/server/main/text -d '{"args":{"v":null}}'      # rejected: .v: expected a str, got None
curl -s -X POST http://127.0.0.1:8021/__jac/call/server/main/number -d '{"args":{"v":null}}'    # {"ok": true, "data": "None"}
kill %1
```

Run 2026-11-30:

| Parameter | `null` | left out |
|---|---|---|
| `str \| None` | refused | refused (missing field) |
| `str \| None = None` | refused | `None` |
| `str \| None = "d"` | refused | not run |
| `None \| str` | refused | not run |
| `list[str] \| None` | refused | not run |
| field `str \| None` of an object argument | refused | not run |
| `int \| None` | `None` | not run |
| `bool \| None` | `None` | not run |

Not run: other optional types (`float`, `dict`, an `obj`), results (rather than arguments) that are `None`, and a call from a native or browser space.

## Expected
`neojac docs apps/crossings` ("What crosses, and in what form"): `None` crosses as itself, a union of several types besides `None` is refused (so one type or `None` is not), and decoding refuses "a value of the wrong JSON type". `null` is the JSON of `None`, so it should be taken wherever the declared type allows `None`.

## Workaround
The REST bridge leaves the argument out when there is no text to send, and the endpoints declare `body: str | None = None` (`WORKAROUND(GAP-060)` in `plugins/rest_bridge/impl/bridge.impl.jac` and `app/rest.jac`).

## Cause
Unknown.
