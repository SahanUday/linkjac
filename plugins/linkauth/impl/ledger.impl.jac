impl Ledger.postinit {
    self.lock = threading.Lock();
    self.held_file = -1;
}

def stamp_of(path: str) -> str {
    if not os.path.exists(path) {
        return "";
    }
    found = os.stat(path);
    return f"{found.st_ino}:{found.st_mtime_ns}:{found.st_size}";
}

impl Ledger.__enter__ -> Ledger {
    self.lock.acquire();
    try {
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True);
        self.held_file = os.open(self.path + ".lock", os.O_RDWR | os.O_CREAT, 0o600);
        wait_for_lock(self.held_file);
        self.seen = "";
        self.refresh();
    } except Exception {
        release(self);
        raise;
    }
    return self;
}

def wait_for_lock(held_file: int) {
    while True {
        try {
            fcntl.flock(held_file, fcntl.LOCK_EX | fcntl.LOCK_NB);
            return;
        } except BlockingIOError {
            time.sleep(0.01);
        }
    }
}

def release(ledger: Ledger) {
    if ledger.held_file >= 0 {
        os.close(ledger.held_file);
        ledger.held_file = -1;
    }
    ledger.lock.release();
}

impl Ledger.__exit__(kind: any, error: any, trace: any) {
    release(self);
}

impl Ledger.refresh {
    stamp = stamp_of(self.path);
    if stamp == self.seen {
        return;
    }
    kept: dict[str, any] = {"users": [], "tokens": [], "sessions": []};
    if stamp {
        with open(self.path, encoding="utf-8") as source {
            kept = json.load(source);
        }
    }
    users: dict[str, User] = {};
    tokens: dict[str, ApiToken] = {};
    sessions: dict[str, LoginSession] = {};
    for row in kept["users"] {
        users[row["username"]] = User(
            username=row["username"],
            password=row["password"],
            email=row["email"],
            first_name=row["first_name"],
            last_name=row["last_name"],
            is_staff=row["is_staff"],
            is_superuser=row["is_superuser"],
            is_active=row["is_active"],
            date_joined=row["date_joined"],
        );
    }
    for row in kept["tokens"] {
        kept_as = row["digest"] if "digest" in row else digest(row["key"]);
        tokens[kept_as] = ApiToken(
            digest=kept_as, username=row["username"], name=row["name"], created=row["created"]
        );
    }
    for row in kept["sessions"] {
        sessions[row["digest"]] = LoginSession(
            digest=row["digest"], username=row["username"], expires=row["expires"]
        );
    }
    self.users = users;
    self.tokens = tokens;
    self.sessions = sessions;
    self.seen = stamp;
}

def user_row(user: User) -> dict[str, any] {
    return {
        "username": user.username,
        "password": user.password,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "is_staff": user.is_staff,
        "is_superuser": user.is_superuser,
        "is_active": user.is_active,
        "date_joined": user.date_joined,
    };
}

impl Ledger.save {
    kept = {
        "users": [user_row(u) for u in self.users.values()],
        "tokens": [
            {"digest": t.digest, "username": t.username, "name": t.name, "created": t.created}
            for t in self.tokens.values()
        ],
        "sessions": [
            {"digest": s.digest, "username": s.username, "expires": s.expires}
            for s in self.sessions.values()
        ],
    };
    folder = os.path.dirname(self.path) or ".";
    fresh = f"{self.path}.{secrets.token_hex(8)}.new";
    handle = os.open(fresh, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600);
    try {
        with os.fdopen(handle, "w") as out {
            json.dump(kept, out);
            out.flush();
            os.fsync(out.fileno());
        }
        os.replace(fresh, self.path);
    } finally {
        if os.path.exists(fresh) {
            os.remove(fresh);
        }
    }
    directory = os.open(folder, os.O_RDONLY);
    try {
        os.fsync(directory);
    } finally {
        os.close(directory);
    }
    self.seen = stamp_of(self.path);
}

impl new_key -> str {
    return secrets.token_hex(20);
}

impl digest(token: str) -> str {
    return hashlib.sha256(token.encode("utf-8")).hexdigest();
}
