---
id: GAP-059
title: An auth plugin is not told which endpoint is asked for, so it cannot limit an API token to the API
kind: limitation
severity: major
status: worked-around
area: auth
milestone: M6
found: 2026-11-26
neojac: 0.4.0
command: curl -X POST /__jac/call/api/admin/export_bookmarks -H "Authorization: Token <API key>"
code:
---

## Symptom
In linkding an API token opens the REST API only; the web pages and their actions need a signed-in session. In the port an API token is accepted by every `:protect` endpoint: run 2026-11-26, a key made with `create_token` sent to `/__jac/call/api/admin/export_bookmarks` answered 200 with the account's export. `Auth.caller(headers)` is given the request's headers and nothing about what is asked for, so the plugin cannot accept a key for some endpoints and refuse it for others.

## Repro
```sh
neojac --version                      # neojac 0.4.0 (linux-x86_64, bdb6b2746f64)
neojac docs apps/stdjac-server        # "What a plugin conforms to": caller(headers: dict[str, str]) -> str | None
# in app/: neojac build api; start dist/api-linux-x86_64/api with LD_SUPERUSER_NAME=probe LD_SUPERUSER_PASSWORD=probe-pass
#          JAC_API_DATA=<empty dir> JAC_API_LISTEN=127.0.0.1:8011
KEY=$(curl -s -X POST http://127.0.0.1:8011/__jac/auth/create_token -d '{"username":"probe","password":"probe-pass"}' | sed -n 's/.*"token": *"\([0-9a-f]*\)".*/\1/p')
curl -s -X POST http://127.0.0.1:8011/__jac/call/api/admin/export_bookmarks -H "Authorization: Token $KEY" -d '{"args":{}}'
```

## Expected
The docs promise no more than `caller(headers)`, so a limitation: the plugin (or the endpoint) should be able to tell kinds of credential apart, for example by being given the endpoint, or by an endpoint asking which kind signed its caller in.

## Workaround
Closed in the port on 2026-11-30 by the transport and the auth plugin together, which works only because both are ours. The bridge marks every request under `/api/` with a header (`x-linkjac-api`, library `token_header`) and removes that header from whatever a client sends; `plugins/linkauth` takes an API token only on a marked request, under either keyword, and takes a signed-in session anywhere (`WORKAROUND(GAP-059)` in `libraries/token_header/api_mark.jac`, `plugins/rest_bridge/impl/bridge.impl.jac` and `plugins/linkauth/impl/keyring.impl.jac`). With another transport bound, no request is marked and API tokens open nothing.

Refusing the `Token` keyword outside `/api/` in the transport alone would not have been enough: the same key sent as `Bearer` would still open every endpoint, and the transport cannot tell a key from a session without knowing the plugin's token formats. On the original both keywords are refused outside the API (run 2026-11-30: `/settings/export`, `/settings/general`, `/settings/integrations`, `/bookmarks`, `/tags` answer 302 to the login page; form posts 403).

The cost: the command-line app's `JAC_REMOTE_TOKEN` has to be a signed-in session (`POST /__jac/auth/login`, two weeks), no longer an API token.

Checks: `parity/test_api_token_scope.py` (12, original first).

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: needs-human. the repro needs app/ and linkauth, which do not build on 0.5.7; the contract in apps/stdjac-server still gives caller(headers) -> str | None and nothing about the endpoint. Run again after the plugin work
- 2026-12-02 neojac 0.5.7: still-open. the app's repro, run with linkauth: an API key is 401 on a :prot call under Token and Bearer, 200 on /api/, a session 200; so it holds only through the transport's mark, and caller(headers) in apps/stdjac-server is still given nothing of the endpoint
