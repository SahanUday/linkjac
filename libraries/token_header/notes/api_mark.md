# api_mark

API mark: how the transport tells the auth plugin that a request is for the REST API, the only place an API token counts.

Tests of the mark of a request to the REST API.

## marked_headers

WORKAROUND(GAP-059): `caller(headers)` is not told what is asked for, so the transport says it in a header of its own.

`headers` as the app is to read them: marked when `to_api`, and never marked because the client said so.

## marked_for_api

Whether the transport marked these headers as a request to the REST API.
