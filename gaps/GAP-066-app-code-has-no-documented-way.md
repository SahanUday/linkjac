---
id: GAP-066
title: App code has no documented way to read a plugin's setting from jac.toml, so a path set there for the transport is written again in code
kind: limitation
severity: nit
status: worked-around
area: transport
milestone: M6
found: 2026-12-01
neojac: 0.4.0
command: neojac docs search "read jac.toml setting from code"
code:
---

## Symptom
The REST bridge is told in `app/jac.toml` which paths are the API's (`api_prefix = "/api/"`) and which are static files (`static_prefix = "/static/"`). The app needs both in code: it builds `next` and `previous` links under `/api/` and favicon addresses under `/static/`. Nothing found lets app code read a plugin's settings, so each path is written twice and nothing holds the two to each other.

## Repro
```sh
neojac --version                      # neojac 0.4.0 (linux-x86_64, bdb6b2746f64)
grep -n "_prefix" app/jac.toml
grep -n "/api/" app/impl/rest_paging.impl.jac ; grep -n "favicon_path" app/favicons.jac
neojac docs search "read jac.toml setting from code"   # 2026-12-01: jac.toml, projects, plugins pages; no function that reads a setting
neojac docs apps/plugins | grep -n "read from"          # "settings are read from jac.toml alone"
```

## Expected
Either a function that gives app code a setting, or the transport telling the app where it is mounted. Only a search was made; reading `jac.toml` as a file at run time was not tried (a built program need not have it beside it: guess).

## Workaround
The paths are written twice, with a comment at the code's copy (`WORKAROUND(GAP-066)` in `app/favicons.jac`, `app/impl/rest_paging.impl.jac` and `app/jac.toml`).

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: still-open. docs: no function gives app code a plugin's setting; docs search found none
