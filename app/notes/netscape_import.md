# netscape_import

Netscape import: the bookmarks of a Netscape file made or updated for one owner, the way linkding imports them.

## __all__

WORKAROUND(GAP-028): names wired in for netscape_import.test.jac only; E1146 flags them under bare check unless listed here.

## ImportResult

How many bookmarks a file listed, how many were imported and how many were refused.

## make_missing_tags

Make every tag the file names that `owner` lacks; names over 64 characters are left out.

## is_refused

Whether a listed bookmark would be refused: a bad URL, a title too long or a date that is not a timestamp.

## add_tags

Link `bookmark` to the tags named, keeping the tags it has.

## save_listed

Save one listed bookmark for `owner`: change the one with the same normalized URL, or make a new one.

The original saves the archived marker only for a bookmark it creates, never for one it updates.

## import_netscape

Import the bookmarks of a Netscape file for `owner`; with `map_private_flag`, a bookmark marked not private becomes shared.

The same address twice in one file: the first is kept, the rest are refused.
