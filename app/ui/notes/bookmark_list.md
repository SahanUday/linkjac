# bookmark_list

Bookmark list: the caller's bookmarks with a search box, a tags region and paging, as shown at /bookmarks.

## BookmarkRow

WORKAROUND(GAP-074): `on_archive` is typed and its call is the lambda's value, so the coroutine is run; typed `any` it was dropped with no error.

One bookmark of the list: its title, its tags, its description and what can be done to it; `on_archive(id, archived)` and `on_remove(id)` are called by its buttons.

## page_href

The address of page `number` of the list at `base` for the query `q`.

## BookmarkList

The caller's live bookmarks, or the archived ones when `archived` is set.

WORKAROUND(GAP-043): one state each, not `has data: ListPage = ListPage()`, which fails in the browser.
