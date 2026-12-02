# bulk_edit_bar

Bulk edit bar: the row above a bookmark list that holds the select-all box, the choice of action, the tag field, Execute and the box that widens the choice to every bookmark of the search.

## BulkEditBar

The bar; it keeps nothing of its own, the list page passes what is chosen and takes each change through `on_action`, `on_tags`, `on_all`, `on_across` and `on_execute`. The tag field shows for Add tags and Remove tags only, and the "All N bookmarks" box once every item of the page is checked.

## bulk_action_options

The actions as (code, label) pairs in linkding's order: Unarchive on the archived list in place of Archive, Share and Unshare when sharing is on, Create HTML snapshot when the server makes snapshots.
