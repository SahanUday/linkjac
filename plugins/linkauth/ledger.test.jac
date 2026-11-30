"""Tests of the ledger."""

import tempfile;
import time;

"""The names of the files in `directory`, in order."""
def names_in(directory: str) -> list[str] {
    return sorted(os.listdir(directory));
}

"""Adds `count` users through `writer`, one change at a time, staying inside each long enough for another writer to arrive."""
def add_users(writer: Ledger, prefix: str, count: int) {
    for number in range(count) {
        with writer {
            name = f"{prefix}{number}";
            time.sleep(0.002);
            writer.users[name] = User(username=name);
            writer.save();
        }
    }
}

"""How many users the file at `path` holds after two threads have added 25 each through the two writers."""
def users_after_two_writers(path: str, first: Ledger, second: Ledger) -> int {
    writers = [
        threading.Thread(target=add_users, args=(first, "a", 25)),
        threading.Thread(target=add_users, args=(second, "b", 25)),
    ];
    for writer in writers {
        writer.start();
    }
    for writer in writers {
        writer.join();
    }
    read = Ledger(path=path);
    read.refresh();
    return len(read.users);
}

test "what is saved is read back, in files only their owner reads" {
    with tempfile.TemporaryDirectory() as top {
        folder = os.path.join(top, "not-there-yet");
        path = os.path.join(folder, "ledger.json");
        written = Ledger(path=path);
        with written {
            written.users["amy"] = User(
                username="amy", password="x", is_staff=True, date_joined=2.0
            );
            written.tokens["t"] = ApiToken(digest="t", username="amy", name="phone", created=3.0);
            written.sessions["d"] = LoginSession(digest="d", username="amy", expires=4.0);
            written.save();
        }
        read = Ledger(path=path);
        read.refresh();
        assert read.users == written.users;
        assert read.tokens == written.tokens;
        assert read.sessions == written.sessions;
        assert names_in(folder) == ["ledger.json", "ledger.json.lock"];
        for name in names_in(folder) {
            assert os.stat(os.path.join(folder, name)).st_mode & 0o777 == 0o600, name;
        }
    }
}

test "a save gives a file that was open to others its owner's mode, whatever was left beside it" {
    with tempfile.TemporaryDirectory() as top {
        path = os.path.join(top, "ledger.json");
        for name in [path, path + ".new"] {
            with open(name, "w") as out {
                out.write("{\"users\": [], \"tokens\": [], \"sessions\": []}");
            }
            os.chmod(name, 0o644);
        }
        ledger = Ledger(path=path);
        with ledger {
            ledger.save();
        }
        assert os.stat(path).st_mode & 0o777 == 0o600;
    }
}

test "a save that fails leaves nothing behind, and the locks free" {
    with tempfile.TemporaryDirectory() as top {
        path = os.path.join(top, "ledger.json");
        ledger = Ledger(path=path);
        failed = False;
        try {
            with ledger {
                # A directory where the file should be: it cannot be replaced.
                os.mkdir(path);
                ledger.save();
            }
        } except OSError {
            failed = True;
        }
        assert failed;
        assert names_in(top) == ["ledger.json", "ledger.json.lock"];
        os.rmdir(path);
        with ledger {
            ledger.save();
        }
        assert os.path.isfile(path);
    }
}

test "a change is made to what the file holds, not to what was read before" {
    with tempfile.TemporaryDirectory() as top {
        path = os.path.join(top, "ledger.json");
        first = Ledger(path=path);
        second = Ledger(path=path);
        with first {
            first.users["amy"] = User(username="amy");
            first.save();
        }
        with second {
            second.users["bo"] = User(username="bo");
            second.save();
        }
        with first {
            assert sorted(first.users.keys()) == ["amy", "bo"];
            del first.users["amy"];
            first.save();
        }
        second.refresh();
        assert list(second.users.keys()) == ["bo"];
    }
}

test "two programs writing at once lose nothing" {
    with tempfile.TemporaryDirectory() as top {
        path = os.path.join(top, "ledger.json");
        assert users_after_two_writers(path, Ledger(path=path), Ledger(path=path)) == 50;
    }
}

test "two threads of one program writing at once lose nothing" {
    with tempfile.TemporaryDirectory() as top {
        path = os.path.join(top, "ledger.json");
        shared = Ledger(path=path);
        assert users_after_two_writers(path, shared, shared) == 50;
        assert shared.held_file == -1;
    }
}

test "a token kept as its key in an older file is kept as the key's digest" {
    with tempfile.TemporaryDirectory() as top {
        path = os.path.join(top, "ledger.json");
        with open(path, "w") as out {
            out.write(
                "{\"users\": [], \"sessions\": [], \"tokens\": [{\"key\": \"plain-key\", \"username\": \"amy\", \"name\": \"n\", \"created\": 1.0}]}",
            );
        }
        ledger = Ledger(path=path);
        with ledger {
            assert ledger.tokens[digest("plain-key")].username == "amy";
            ledger.save();
        }
        with open(path) as source {
            assert "plain-key" not in source.read();
        }
    }
}

test "a new key is 40 hex digits and no two are alike" {
    first = new_key();
    assert len(first) == 40 and all([c in "0123456789abcdef" for c in first]);
    assert new_key() != first;
}
