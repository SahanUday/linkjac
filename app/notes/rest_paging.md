# rest_paging

Paging: the limit and offset of a list request, and the page linkding's API wraps around a list.

## PageWindow

Where a page starts and how many it holds.

## window_of

The window a request asked for, 100 at the start unless `limit` and `offset` say otherwise.

## shown_by

The ones of `found` that `window` shows.

## page_of

The page object: the count, the links to the next and previous page, and the rows of this page.

## link_to

WORKAROUND(GAP-066): `/api/` is jac.toml's api_prefix, which code cannot read.
