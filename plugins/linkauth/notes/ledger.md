# ledger

Ledger: the accounts, API tokens and sign-in sessions, kept in one JSON file that is replaced whole.

Tests of the ledger.

## User

An account, with the fields linkding's user has; `password` is a hash, "" for none usable.

WORKAROUND(GAP-027): users cannot be kept under root, so the plugin keeps them.

## ApiToken

A named API token of a user; it lasts until it is removed, and only the digest of its key is kept.

## LoginSession

A sign-in that ends at `expires`; only the digest of its token is kept.

## Ledger

Everything the plugin keeps, read from and written to the file at `path`; `lock` is for the threads of one program, the file's own lock for programs that share it.

WORKAROUND(GAP-051): a plugin cannot use root or the store, so this is persistence of its own.

## Ledger.refresh

Reads the file again if it is not the one last read or written; a file that is not there holds nothing.

A file written before 2026-11-30 holds the key itself.

## Ledger.__enter__

Takes both locks and reads what the file holds now, so a change is made to the latest and no one else's is lost.

WORKAROUND(GAP-055): the data directory may not exist yet.

The lock is on a file beside the ledger, because the ledger itself is replaced by every save.

## Ledger.save

Replaces the file with what is held now; the caller is inside `with` on this ledger.

A name of its own, made only if nothing has it, so the mode below is the file's from the start.

The file holds password hashes and digests of credentials, so only its owner may read it.

The new name is on disk only once its directory is.

## new_key

A new random token: 40 hex digits, the shape of linkding's API keys.

## digest

What is kept in place of a session's token or an API token's key.

## stamp_of

Which file is at `path` now: every save puts a new one there.

## wait_for_lock

Takes the file's lock, asking again until its holder gives it up.

WORKAROUND(GAP-063): a flock that waits stops every other thread, the holder's among them.

## release

Gives up both locks; closing the file ends its lock.

## names_in

The names of the files in `directory`, in order.

## add_users

Adds `count` users through `writer`, one change at a time, staying inside each long enough for another writer to arrive.

## users_after_two_writers

How many users the file at `path` holds after two threads have added 25 each through the two writers.

## test a save that fails leaves nothing behind, and the locks free

A directory where the file should be: it cannot be replaced.
