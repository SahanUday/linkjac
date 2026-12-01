# rest

REST entry: the one endpoint the transport hands every /api/ request to, and the routing of it by path.

## handle_public

WORKAROUND(GAP-060): `null` is refused for `body`, so its default stands for a body that was not text.

Answer a request to /api/ from a caller who is not signed in: the routes linkding lets anyone read, and 401 for the rest; no `body` means one that was not text.

## handle

WORKAROUND(GAP-032): a @restspec function cannot read the request, so the transport passes the method, path, query, body and origin as arguments.
WORKAROUND(GAP-060): `null` is refused for `body`, so its default stands for a body that was not text.

Answer one request to /api/ for the caller: `path` is the whole path, `query` the text after the question mark.
