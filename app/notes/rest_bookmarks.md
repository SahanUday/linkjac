# rest_bookmarks

Bookmark routes: /api/bookmarks/ and /api/bookmarks/<id>/ as linkding's API answers them.

## shared_route

The reply to GET /api/bookmarks/shared/: the shared bookmarks of everyone who shares; `public_only` is for a caller who is not signed in.

## bookmarks_route

The reply to a request whose path starts with bookmarks, for the bookmarks of `owner`.

## query_filter

The query values every list of bookmarks takes, whoever's they are.

## sharing_owners

UNTESTED(GAP-035): allroots() is empty in `neojac test`, and no API turns sharing on, so this has never run.

## under_bookmark

The paths under one bookmark: itself, its assets, and the two that move it between the lists.

A wrong method is refused before the bookmark is looked for.
