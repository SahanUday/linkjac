# bridge

Rest bridge: a transport that serves HTTP and hands every request under one path prefix to the app as a single call.

Tests for how the bridge reads what the app's REST endpoint answered.

## prefix_now

What the running listener needs while it answers: the settings and the app's own handler.

## Door

The listening socket this transport took for the program.

## Gateway

One request from a client, passed on and answered.

## takes_nothing

Whether nothing of the app takes this request: not a GET, and neither under the API nor one of the runtime's own paths.

WORKAROUND(GAP-057): the app would answer a POST to a page's path with the page.

## answer

The app's own handler for a request.

## header_fault

What linkding says of a `Token` or `Bearer` header that has no key or has spaces in it, or "" for any other header.

WORKAROUND(GAP-054): the auth plugin cannot say why it refuses a header, so the transport does.

## body_length

The bytes of body a `Content-Length` header announces; a header that is not a number announces none, as linkding reads it.

## body_text

A body as text, or None when its bytes are not UTF-8: the app says what that means.

## rest_call_for

The request for the app's one REST endpoint that stands for `sent`: the guarded one when it carries a token, else the public one.

WORKAROUND(GAP-060): a null argument is refused, so a body that is not text is left out and the endpoint's default says it.

WORKAROUND(GAP-059): only a request marked here lets the auth plugin take an API token.

## rest_reply_from

The reply a client of the REST API sees for what the app's REST endpoint answered; a refused token is linkding's "Invalid token."; a file (`__file__` in the body: content type, base64 bytes, a name) is sent as its bytes.

WORKAROUND(GAP-054): a refused token is answered in the runtime's words; linkding's clients expect {"detail": "Invalid token."}.

## RestBridge

WORKAROUND(GAP-037): the standard transport cannot be extended, so this one stands in for it (no streams, limits or keep-alive).
WORKAROUND(GAP-030): @restspec serves GET and POST only, so this transport carries every method.
WORKAROUND(GAP-031): @restspec paths are exact, so every path under the prefix goes to one endpoint.
WORKAROUND(GAP-032): a @restspec function cannot read the request, so the transport passes query, body and origin as arguments.
WORKAROUND(GAP-033): @restspec answers 200 or 500 only, so the endpoint returns the status and the transport sends it.

Serves HTTP with the standard library and sends requests under `api_prefix` to `call_path`.

## RestBridge.api_prefix

The path prefix whose requests become one call of the app: `call_path` is the endpoint for a request with credentials, `public_call_path` for one without.

## RestBridge.send

WORKAROUND(GAP-039): the CLI app reaches the server through the project's one transport, which is this plugin, so it carries calls out too (no streams).

## RestBridge.listen

WORKAROUND(GAP-036): nothing else prints the line that scripts wait for.
