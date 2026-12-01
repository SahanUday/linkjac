# search

Search: a query string and filters turned into the bookmarks of one owner that match, in order.

## __all__

WORKAROUND(GAP-028): names wired in for search.test.jac only; E1146 flags them under bare check unless listed here.

## ParsedQuery

A query string split into plain terms, `#tag` names and the `!untagged` and `!unread` words.

## BookmarkFilter

What a list of bookmarks is narrowed and ordered by; `unread` and `shared` are "off", "yes" or "no"; `legacy` reads the text as all-terms-must-match, `lax` lets a term match a tag name.

## with_search_settings

`narrowing`, set to read its text as `profile` says: the legacy language or not, and whether a term may match a tag name.

## parse_query_string

Split a query string the way linkding's legacy search does.

## search_many

The bookmarks of all `owners` that match every term and tag of the filter, in the filter's order.

## search_bookmarks

The bookmarks of `owner` that match every term and tag of the filter, in the filter's order.

## refuses_choice

Whether a "yes" or "no" choice rules a bookmark out, given its flag; any other choice rules out nothing.

## passes_flags

Whether a bookmark is in the archived state asked for and passes the unread, shared and date limits of the filter.

## matches_legacy

Whether a bookmark has every term, tag and keyword of a legacy query.

## not_after

Whether `stamp` is at or before the time `limit` names.

A limit that is empty or not a time excludes nothing, as linkding ignores a date it cannot read.

## title_key

A bookmark's title, or its URL when it has none, in lower case, for sorting.

## added_key

When a bookmark was added, for sorting.

## modified_key

When a bookmark was last changed, for sorting.

## in_order

The bookmarks sorted by `order`: added, modified or title, ascending or descending.

## test tag terms need every named tag, ignoring case

WORKAROUND(GAP-026): every test of a module shares one root, so tags here are named for this test.

## test newest first by default, and titles sort ignoring case

WORKAROUND(GAP-026): every test of a module shares one root, so this test filters to names of its own.
