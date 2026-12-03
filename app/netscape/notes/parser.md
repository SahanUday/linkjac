# parser

Netscape parse: a Netscape bookmark file read into the bookmarks it lists, the way linkding reads one.

## archived_marker

The marker linkding writes into a bookmark's tags for an archived bookmark.

## notes_open

The text that opens a bookmark's notes inside its description, as linkding writes it; the exporter writes it and the parser reads it.

## notes_close

The text that closes them.

## NetscapeBookmark

One bookmark as a Netscape file lists it, with its dates still as written.

## NetscapeReader

Reads the tags of a Netscape file in order and collects the bookmarks they describe.

## parse_netscape

The bookmarks a Netscape file lists, in file order.

## NetscapeReader.begin_bookmark

A bookmark is private unless the file says PRIVATE="0".
