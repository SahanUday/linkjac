"""Ledger: the accounts, API tokens and sign-in sessions, kept in one JSON file that is replaced whole."""

import json;
import os;
import time;
import fcntl;
import hashlib;
import secrets;
import threading;

"""An account, with the fields linkding's user has; `password` is a hash, "" for none usable."""
# WORKAROUND(GAP-027): users cannot be kept under root, so the plugin keeps them.
obj User {
    has username: str,
        password: str = "",
        email: str = "",
        first_name: str = "",
        last_name: str = "",
        is_staff: bool = False,
        is_superuser: bool = False,
        is_active: bool = True,
        date_joined: float = 0.0;
}

"""A named API token of a user; it lasts until it is removed, and only the digest of its key is kept."""
obj ApiToken {
    has digest: str,
        username: str,
        name: str,
        created: float = 0.0;
}

"""A sign-in that ends at `expires`; only the digest of its token is kept."""
obj LoginSession {
    has digest: str,
        username: str,
        expires: float;
}

"""Everything the plugin keeps, read from and written to the file at `path`; `lock` is for the threads of one program, the file's own lock for programs that share it."""
# WORKAROUND(GAP-051): a plugin cannot use root or the store, so this is persistence of its own.
obj Ledger {
    has path: str,
        users: dict[str, User] = {},
        tokens: dict[str, ApiToken] = {},
        sessions: dict[str, LoginSession] = {},
        seen: str = "",
        lock: threading.Lock postinit,
        held_file: int postinit;

    def postinit;

    """Reads the file again if it is not the one last read or written; a file that is not there holds nothing."""
    def refresh;

    """Takes both locks and reads what the file holds now, so a change is made to the latest and no one else's is lost."""
    def __enter__ -> Ledger;

    def __exit__(kind: any, error: any, trace: any);

    """Replaces the file with what is held now; the caller is inside `with` on this ledger."""
    def save;
}

"""A new random token: 40 hex digits, the shape of linkding's API keys."""
def new_key -> str;

"""What is kept in place of a session's token or an API token's key."""
def digest(token: str) -> str;
