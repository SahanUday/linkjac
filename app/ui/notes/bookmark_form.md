# bookmark_form

Bookmark form: the fields of one bookmark and the Save and Cancel buttons, for the add and edit pages.

## BookmarkForm

WORKAROUND(GAP-047): the initial values come in as `url0`, `tags0`, ...; a prop named like its `has` passes check and fails the build.

The form for bookmark `bookmark_id` (0 for a new one), starting from the values given.

WORKAROUND(GAP-047): state named like the prop would not build.
