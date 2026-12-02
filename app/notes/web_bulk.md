# web_bulk

Web bulk edit: the one call the list page makes to run an action of its bulk bar on the bookmarks it chose, or on every bookmark of its search.

## __all__

WORKAROUND(GAP-028): names wired in for web_bulk.test.jac only; E1146 flags them under bare check unless listed here.

## bulk_edit

Runs `action` on the caller's bookmarks `ids`, or on every match of the list's search when `across`, and gives how many it acted on; the tags are text with spaces between names.

## chosen_bookmarks

The bookmarks an action covers: every match of the search when `across` (the ids are then ignored, as linkding ignores them), else the caller's bookmarks among `ids`, each once.

## refresh_from_website

Reads the page again and takes its title and description when it has them, over what was there, as linkding's refresh does; it is done inside the call, where linkding queues a task.
