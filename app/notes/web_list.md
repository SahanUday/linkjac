# web_list

Web list: one page of the caller's bookmarks, and the tags of what matched, as the bookmark list page shows them.

## __all__

WORKAROUND(GAP-028): names wired in for web_list.test.jac only; E1146 flags them under bare check unless listed here.

## ListedBookmark

A bookmark as the list page shows it.

## ListedTag

A tag of the matched bookmarks and how many of them carry it.

## ListPage

What the list page shows: one page of bookmarks, how many pages there are, and the tags of all the matches; `snapshots` says the server makes snapshots, which decides whether the bulk bar offers one.

## matches_of

Every bookmark of the caller that the list's search finds, not cut into pages; the list and the bulk bar's "All N bookmarks" read the same set through it.

## bookmark_page

The caller's bookmarks that match `q`, page `page` of them (counted from 1), as the profile's page size cuts them.

## tags_of_matches

The tags of `found` with the number of bookmarks carrying each, in name order.

## SearchChoices

The sort and the shared and unread filters of a list, as linkding names them (`added_desc`, `off`, `yes`, `no`).

## choices_of

The choices the address gave, and for each it left empty the profile's saved one, and failing that the default; the API never uses the saved ones.
