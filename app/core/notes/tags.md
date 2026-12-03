# tags

Tags: the nodes that label bookmarks, how their names are written, and finding or making one.

## tag_id_of

The id of a tag, for sorting.

## name_key

The form of a tag name that names compare by: lower case.

## sanitize_tag_name

A tag name with outer spaces cut and inner spaces made hyphens.

## parse_tag_string

The distinct names in comma-separated text, sanitized, ignoring case (the last spelling is kept, as linkding does), sorted by lower-case name.

## find_tag

The tag of `owner` with this name, ignoring case, or None.

## find_tag_by_id

The tag of `owner` with this id, or None.

## list_tags

Every tag of `owner`, oldest first.

## delete_tag

Take a tag out of the graph with its links; the bookmarks that had it stay.

## rename_tag

Give a tag the sanitized name `called`; False, and no change, when that is empty or another tag has the name already.

## find_or_make_tag

The tag of `owner` with this name, made when there is none.
