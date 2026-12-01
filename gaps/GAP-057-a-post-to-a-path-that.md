---
id: GAP-057
title: A POST to a path that is only a page answers 200 with the HTML shell
kind: gap
severity: minor
status: open
area: ui
milestone: M6
found: 2026-11-26
neojac: 0.4.0
command: curl -X POST /register (served app with pages)
code:
---

## Symptom
In the served app, which serves pages, `POST /register` with a JSON body answered 200 with the page's HTML shell, and so did `POST /signup` and `POST /accounts/signup/`. Nothing took the request. linkding answers 404 to each. Seen through the project's transport (`plugins/rest_bridge`), which hands every request outside `/api/` to the handler the program gives `Transport.listen`; the same under the standard `http` transport was not run.

On 0.5.7 (2026-12-01), under the standard `http` transport: a path that matches no page route (`/signup`, `/accounts/signup/`) answers 404 with the HTML shell as its body, for GET, POST, PUT and DELETE. On a page's own route (`/register`) all four still answer 200 with the shell.

2026-12-01: the bridge's own 404 for these requests is removed in the 0.5.7 port, since the standard handler answers 404 for a path with no route (parity 213/214, guard 46/46 without it).

## Repro
```sh
neojac --version                      # neojac 0.4.0 (linux-x86_64, bdb6b2746f64)
# build app/ (neojac build), start dist/api-linux-x86_64/api with JAC_API_DATA=<empty dir> JAC_API_LISTEN=127.0.0.1:8011
curl -i -X POST http://127.0.0.1:8011/register -d '{}'
```

## Expected
`neojac docs apps/pages` says "A request for a path that is not a file of the bundle ... gets `index.html`", without saying which methods. A POST that no endpoint takes was expected to be 404 or 405, as a page is something a browser asks for with GET.

## Workaround
None since the 0.5.7 port. On 0.4.0 `plugins/rest_bridge` answered 404 itself to a request that was no GET and outside `/api/` and `/__jac/`.

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: changed. scratch app with a pages/register.jac page: POST, PUT, DELETE and GET /register answer 200 with the HTML shell; paths with no route now answer 404 with the shell as body
