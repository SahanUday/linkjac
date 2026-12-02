---
id: GAP-065
title: A page's session token is kept in the browser's localStorage, with no documented way to use a cookie instead
kind: limitation
severity: minor
status: open
area: auth
milestone: M6
found: 2026-12-01
neojac: 0.4.0
command: neojac docs apps/pages
code:
---

## Symptom
A signed-in page keeps its session token in `localStorage` under `jac_token`, where any script running on the page can read it. linkding keeps its session in a cookie. No setting of the app or of an auth plugin that chooses a cookie was found. Found while reviewing `plugins/linkauth` (M6); read in the docs, not exercised by an attack.

## Repro
```sh
neojac --version                      # neojac 0.4.0 (linux-x86_64, bdb6b2746f64)
neojac docs apps/pages | grep -n "localStorage"     # "Signing in": the session's token is kept in the browser's localStorage (under jac_token)
neojac docs search "cookie"           # 2026-12-01: pages on neojac browse, http.cookies, urllib; none on a session cookie
```

## Expected
`neojac docs apps/pages` ("Signing in") says where the token is kept and gives no alternative. A server-rendered app being ported would be expected to be able to keep a session where page scripts cannot read it (an HttpOnly cookie). No search finding a page is not proof that none exists.

## Workaround
None. The port's pages run no third-party scripts beyond their npm packages.

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: still-open. docs: apps/pages still keeps the session token in localStorage under jac_token; docs search 'cookie' finds no session cookie
