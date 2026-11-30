"""Reply: what the REST layer answers with: a status and a JSON body, in the shapes linkding's API uses."""

import from refusal.body { not_found, refusal_body }

"""A status and the text of a body; an empty body is sent with no content type."""
obj ApiReply {
    has status: int,
        body: str = "";
}

# WORKAROUND(GAP-033): @restspec answers 200 or 500 only, so the status travels inside the reply and the transport sends it.
"""A reply whose body is the JSON of `value`."""
def reply_json(status: int, value: any) -> ApiReply;

"""The 404 reply for a path that no route takes."""
def reply_not_found -> ApiReply;

"""A reply of the form {"detail": text}, which linkding uses for every refusal that is not a field error."""
def reply_detail(status: int, detail: str) -> ApiReply;

"""A 400 reply that names each field with its messages."""
def reply_field_errors(errors: dict[str, list[str]]) -> ApiReply;

"""The 405 reply for a request whose method the route does not take."""
def reply_not_allowed(method: str) -> ApiReply;

"""The 400 reply for a body that no object can be read from: one that is not text or not JSON, or JSON of another kind."""
def reply_bad_body(body: str | None) -> ApiReply;

"""A 200 reply that is a file: the transport sends the bytes (base64 text) with `content_type`, as a download named `filename` unless that is empty."""
def reply_file(content_type: str, data: str, filename: str) -> ApiReply;

"""A reply with no body."""
def reply_empty(status: int) -> ApiReply;
