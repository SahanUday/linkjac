# assets

Assets: the snapshot of a bookmark's page, asked for when the bookmark is made and filled in later by background work.

## snapshots_enabled

Whether this server makes page snapshots at all: LD_ENABLE_SNAPSHOTS is true, 1 or yes, the setting linkding reads.

## ask_for_snapshot

Asks for a snapshot of `bookmark`'s page if the server makes them and `owner`'s profile wants them; the asset is pending until a job fills it in.

## request_snapshot

Asks for a snapshot of `bookmark`'s page whenever the server makes them, whatever the profile says, as linkding's bulk action does; the asset is pending until a job fills it in.

## assets_of

The assets of `bookmark`, oldest first.

## find_asset

The asset of `bookmark` with this id, or None.

## complete_snapshot

Marks `asset` done with the page text it holds, and stamps the bookmark as changed.

WORKAROUND(GAP-076): no unit test; a test block cannot make a File, the snapshot checks of parity cover it.

## delete_asset

Removes `asset`.

## fail_snapshot

Marks `asset` as a failure.

## seed

WORKAROUND(GAP-048): built from Bookmark itself, because a wire for create_bookmark used only by this test file is refused by neojac check.
