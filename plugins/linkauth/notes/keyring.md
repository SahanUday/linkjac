# keyring

Keyring: the auth abstraction as linkding has it: Token or Bearer credentials, named API tokens, no sign-up, accounts made by an admin.

Tests of the keyring: sign-in, tokens, sessions and who may make accounts.

## LinkAuth

WORKAROUND(GAP-034, GAP-046, GAP-050): the standard accounts plugin reads only Bearer, keeps sign-up open and cannot be extended.

Accounts and API tokens; the first account comes from LD_SUPERUSER_NAME and LD_SUPERUSER_PASSWORD, as linkding's does.

## LinkAuth.path

`path` is the file (`linkauth.json` in the app's data directory unless given), `session_seconds` how long a sign-in lasts (linkding's two weeks), `rounds` the rounds of a password's hash.

## LinkAuth.checked_user

The active account these name and password belong to, or `Rejected` in linkding's words.

A name with nothing to try against costs a hash too, so the time taken does not tell which names exist.

## LinkAuth.add_user

Makes an account, which an admin asks for with their own name and password.

## LinkAuth.create_token

Makes a named API token for the account whose name and password are given.

The only time the key is seen: what is kept cannot be turned back into it.

## LinkAuth.delete_token

Removes one of that account's API tokens.

## credential

The credential of an `Authorization: Token <key>` or `Bearer <key>` header, the keyword in any case, or "".

## is_username

Whether `username` is one linkding's user model takes: up to 150 letters, digits and @ . + - _.

## LinkAuth.open

Written even when nothing is added: an older file loses its readable keys and a loose mode.

## LinkAuth.caller

An API token opens the REST API only, as linkding's does; pages and their actions want a session.
WORKAROUND(GAP-059): `caller` is not told what is asked for, so the transport's mark says it.

## LinkAuth.answer

WORKAROUND(GAP-053): the app cannot call this plugin, so accounts and tokens are made by actions that take a name and password.

## LinkAuth.leave

Signing out ends a session; an API token stays until it is removed.

## FakeHost

A host that gives a data directory and the two superuser settings.
