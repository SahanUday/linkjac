# web_form

Web form: saving one bookmark from the add and edit pages, and the answer that tells the page whether it was saved.

## SaveResult

Whether a save went through, and the message to show beside the address when it did not.

## BookmarkFields

The fields of one bookmark as the form shows them; `found` is False when the caller has no such bookmark.

## bookmark_fields

The fields of the caller's bookmark `bookmark_id`, with its tags separated by spaces.

## save_bookmark

Save a bookmark for the caller: change bookmark `bookmark_id`, or with 0 make a new one (or change the one with the same address); tags are separated by spaces.
