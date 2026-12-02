# bulk_changes

Bulk changes: one change made to many of a caller's bookmarks at once (archive, delete, read, share, tags), as linkding's bulk bar makes it.

## __all__

WORKAROUND(GAP-028): names wired in for bulk_changes.test.jac only; E1146 flags them under bare check unless listed here.

## change_bookmarks

Applies `action` to each of `targets` and gives how many there were; every action but delete sets the date the bookmark was changed, as linkding's does.

## add_tags_to

Adds the named tags, made when missing and not twice when the bookmark has one already under another case.

## take_tags_from

Takes the named tags off; a name no tag has is made, as linkding makes it, so the tag list grows by it.

## set_flag

Sets the flag that `action` names (archived, read, shared and their opposites); the date it was changed moves.
