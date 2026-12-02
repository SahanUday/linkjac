# bookmark_list

Bookmark list: the caller's bookmarks with a search box, a tags region and paging, as shown at /bookmarks.

## BookmarkRow

WORKAROUND(GAP-074): `on_archive` is typed and its call is the lambda's value, so the coroutine is run; typed `any` it was dropped with no error.

One bookmark of the list: its title, its tags, its description and what can be done to it; `on_archive(id, archived)` and `on_ask(kind, id)` (kind `remove`, `read` or `unshare`) are called by its buttons. The Unread and Shared marks show for an unread bookmark and, when sharing is on, a shared one.

## tag_query

The query `q` with the tag `name` added, in parentheses first when `q` has an `or` outside any parentheses or quotes, as linkding does.

WORKAROUND(GAP-079): no unit test; a test block in a browser-space module does not build, so a browser check covers it.

## list_address

The address of page `number` of the list at `base` for the query `q`, with the choices that differ from the saved ones; a `number` of 0 names no page.

## BookmarkList

The caller's live bookmarks, or the archived ones when `archived` is set, as the choices in the address or the saved ones order and narrow them.
