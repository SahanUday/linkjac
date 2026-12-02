# rest_call

Call: one REST request as the router sees it: the method, the path below /api/, the query values and the body.

## ApiCall

A request to /api/ with its path split into segments and its query read into values.

## make_call

The call for a request: `path` is the whole path, `query` the text after the question mark.

## query_value

The value of a query parameter, or `fallback` when it is not there.

## id_in_path

The id a path segment names, or 0 for one that is not a plain number that fits; ids start at 1, so 0 finds nothing.

## body_object

The body read as a JSON object, one with no fields when nothing was sent, or None when it is not an object.
