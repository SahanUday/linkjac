# bookmarks

Bookmarks: the nodes that hold a saved link, their tag links, and making, changing and removing them.

## Asset

A file kept for a bookmark: today the snapshot of its page, `pending` until background work fills it in, then held as a `File`.

## BookmarkDraft

What a client gives to save or change a bookmark, with tags as comma-separated text.

## set_tags

Make the links from `bookmark` to the tags named in the text, dropping the old ones.

## find_existing

The bookmark of `owner` whose URL normalizes like `url`, or None.

A bookmark saved with no normal form (an empty one) is found by its exact URL.

## find_bookmark

The bookmark of `owner` with this id, or None.

## draft_of

A draft that carries every field of `bookmark` as it is now, so a partial change can start from it.

## create_bookmark

Save a draft: change the bookmark that has the same normalized URL, or make a new one.

## update_bookmark

Replace every field of `bookmark` the draft carries, and its tags, and stamp the change.

## touch

Stamp a bookmark as changed now.

## set_archived

Mark a bookmark archived or not archived, and stamp the change.

## delete_bookmark

Take a bookmark out of the graph with its links; its tags stay.

## list_bookmarks

Every bookmark under `owner`, in the order they were made.

## tag_names_of

The names of the tags of one bookmark, sorted ignoring case.

## tag_name_key

The tag's name in the form names compare by.

## tag_counts

Every tag of `owner` with the number of bookmarks that carry it, by name ignoring case.

## mark_read

Clears the unread flag without touching the date changed: linkding's list action saves a bookmark without moving it.

## stop_sharing

Clears the shared flag without touching the date changed, as `mark_read` does.
