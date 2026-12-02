# web_actions

Web actions: archiving, unarchiving and removing one bookmark of the caller from the list page.

## __all__

WORKAROUND(GAP-028): names wired in for web_actions.test.jac only; E1146 flags them under bare check unless listed here.

## archive_bookmark

Archive the caller's bookmark `bookmark_id`, or unarchive it when `archived` is False; False when there is no such bookmark.

## remove_bookmark

Remove the caller's bookmark `bookmark_id`; False when there is no such bookmark.

## mark_bookmark_read

Marks the caller's bookmark `bookmark_id` read; False when there is no such bookmark. The date it was changed is left as it was, as linkding's list action leaves it.

## unshare_bookmark

Stops sharing the caller's bookmark `bookmark_id`; False when there is no such bookmark.
