# web_tags

Web tags: the tags table of the tags page, and making, renaming and removing a tag from it.

## TagRow

A tag as the table shows it: its id, its name and how many bookmarks carry it.

## TagTable

What the tags page shows: the rows that match, and how many tags the caller has in all.

## tag_table

The tags of the caller whose name has `search` in it, ignoring case, in the order `sort` names: `name_asc`, `name_desc`, `count_desc` or `count_asc`; `unused` keeps those on no bookmark.

## tag_name

The name of the caller's tag `tag_id`, or "" when there is none.

## save_tag

Make a tag, or rename tag `tag_id` (0 makes one); the answer is an error message, or "" when it went through.

## remove_tag

Remove the caller's tag `tag_id` from its bookmarks and from the caller.

## sorted_rows

The rows sorted by `sort`.

## row_name_key

A row's name in lower case, for sorting.

## row_count_key

A row's bookmark count, for sorting.
