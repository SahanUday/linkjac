import json;
import os;
import time;
import fcntl;
import hashlib;
import secrets;
import threading;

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

obj ApiToken {
    has digest: str,
        username: str,
        name: str,
        created: float = 0.0;
}

obj LoginSession {
    has digest: str,
        username: str,
        expires: float;
}

obj Ledger {
    has path: str,
        users: dict[str, User] = {},
        tokens: dict[str, ApiToken] = {},
        sessions: dict[str, LoginSession] = {},
        seen: str = "",
        lock: threading.Lock postinit,
        held_file: int postinit;

    def postinit;
    def refresh;
    def __enter__ -> Ledger;

    def __exit__(kind: any, error: any, trace: any);
    def save;
}

def new_key -> str;
def digest(token: str) -> str;
