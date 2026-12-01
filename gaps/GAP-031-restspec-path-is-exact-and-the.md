---
id: GAP-031
title: restspec path is exact and the function takes no parameters: /api/tags/5/ cannot be served
kind: limitation
severity: major
status: worked-around
area: transport
milestone: M2
found: 2026-11-23
neojac: 0.4.0
command:
code:
---

## Symptom
A `@restspec` path matches only itself, and the function takes no parameters, so there is no way to serve `/api/tags/<id>/` or `/api/bookmarks/<id>/`. `GET /api/tags/5/` and `GET /api/tags` (no trailing slash) both answer `404 not found`, though `/api/tags/` is served.

## Repro
```sh
neojac --version
# scratch project: jac.toml `[project] name = "t"`; archwire.jac:
#   graph layers { layer all { *; } }
#   graph spaces { space api: native { m; } app api { run api; } }
# m.jac:
#   @restspec(method=HTTPMethod.GET, path="/api/tags/", produces="application/json", envelope=False)
#   def:pub tags_list -> str { return "{\"results\":[]}"; }
#   @restspec(method=HTTPMethod.POST, path="/api/tags/", produces="application/json", envelope=False)
#   def:pub tags_create -> str { return "{\"id\":1}"; }
neojac fmt --fix . && neojac build api
JAC_API_DATA=$(mktemp -d) JAC_API_LISTEN=127.0.0.1:8311 dist/api-linux-x86_64 &
curl -s -i http://127.0.0.1:8311/api/tags/5/ | sed -n 1p   # 404
curl -s -i http://127.0.0.1:8311/api/tags | sed -n 1p     # 404
kill %1
```

## Expected
`neojac docs apps/server`, same section: `path` is "Absolute: one that does not start with `/` does not compile"; "The function takes no parameters." Nothing there or in `neojac docs apps/stdjac-server` mentions a pattern or a path parameter. (`neojac docs apps/pages` has `*name` route parameters for pages, not for `@restspec`.) Documented as it is; linkding needs ids in the path.

## Workaround
The bridge hands the whole path to one app endpoint (`rest.handle`), which does the routing, ids included, in Jac (`WORKAROUND(GAP-031)` in `plugins/rest_bridge/bridge.jac`). Cost: a transport plugin of ~200 lines that has to stand in for the standard `http` transport (no streams, no keep-alive, none of its limits: GAP-037).

## Later use (2026-11-23, M5 S3)
A second need for a path with a variable part: linkding serves a favicon at `/static/<file name>` and its API shows that address in `favicon_url`. The same workaround is used: the bridge has a second prefix (`static_prefix`, `WORKAROUND(GAP-031)` in `plugins/rest_bridge/bridge.jac`) and sends the whole path to `rest.handle_public`, which answers `{type, base64}`; the bridge unpacks it into the bytes and the content type (the app's own replies are JSON, `neojac docs apps/server` "Replies"). `@restspec`'s `produces` (a content type for an unenveloped body) was not tried for bytes, and its path is exact anyway. The served image was fetched with `httpx` in the favicon checks (`parity/test_jobs_favicon.py`, 4/4 on both apps).

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: still-open. same app: /api/tags/ 200, /api/tags/5/ and /api/tags 404; apps/server: the path is exact and the function takes no parameters
