# rest_reply

Reply: what the REST layer answers with: a status and a JSON body, in the shapes linkding's API uses.

## ApiReply

A status and the text of a body; an empty body is sent with no content type.

## reply_json

WORKAROUND(GAP-033): @restspec answers 200 or 500 only, so the status travels inside the reply and the transport sends it.

A reply whose body is the JSON of `value`.

## reply_not_found

The 404 reply for a path that no route takes.

## reply_detail

A reply of the form {"detail": text}, which linkding uses for every refusal that is not a field error.

## reply_field_errors

A 400 reply that names each field with its messages.

## reply_not_allowed

The 405 reply for a request whose method the route does not take.

## reply_bad_body

The 400 reply for a body that no object can be read from: one that is not text or not JSON, or JSON of another kind.

## reply_file

A 200 reply that is a file: the transport sends the bytes (base64 text) with `content_type`, as a download named `filename` unless that is empty.

## reply_empty

A reply with no body.
