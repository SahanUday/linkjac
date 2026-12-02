---
id: GAP-063
title: A thread blocked in fcntl.flock stops every other thread of a native program, so two threads taking one file lock hang it
kind: bug
severity: major
status: worked-around
area: compiler
milestone: M6
found: 2026-12-01
neojac: 0.4.0
command: neojac build stall.jac -o stall && timeout 15 ./stall flock
code:
---

## Symptom
While one thread of a native program is blocked in `fcntl.flock(fd, fcntl.LOCK_EX)`, no other thread runs. If the lock it waits for is held by another thread of the same program, nothing ever releases it: the program hangs, with no error. A blocking `os.read` on an empty pipe, in the same place, stops only its own thread, and the same program in CPython runs on. Found 2026-11-30 by a `neojac test` in `plugins/linkauth` (two threads writing one file under its lock) that never ended.

## Repro
```sh
neojac --version                      # neojac 0.4.0 (linux-x86_64, bdb6b2746f64)
mkdir gap063 && cd gap063
printf '[project]\nname = "gap063"\narchwire = false\n\n[check.lint]\nignore = ["strip-comments", "strip-docstrings"]\n' > jac.toml
cat > stall.jac <<'JAC'
"""Spike: whether a thread blocked in a call stops the other threads."""

import os;
import sys;
import time;
import fcntl;
import threading;

"""Blocks until the call it is given returns: a held file lock, or a pipe with nothing in it."""
def blocked(kind: str, fd: int) {
    print("thread: calling", kind, flush=True);
    if kind == "flock" {
        fcntl.flock(fd, fcntl.LOCK_EX);
    } else {
        os.read(fd, 1);
    }
    print("thread: returned", flush=True);
}

with entry {
    kind = sys.argv[1];
    if kind == "flock" {
        held = os.open("stall.lock", os.O_RDWR | os.O_CREAT, 0o600);
        fcntl.flock(held, fcntl.LOCK_EX);
        waiting = os.open("stall.lock", os.O_RDWR, 0o600);
    } else {
        (waiting, held) = os.pipe();
    }
    thread = threading.Thread(target=blocked, args=(kind, waiting), daemon=True);
    thread.start();
    for tick in range(5) {
        time.sleep(0.1);
        print("main: tick", tick, flush=True);
    }
    if kind == "flock" {
        os.close(held);
    } else {
        os.write(held, b"x");
    }
    print("main: released", flush=True);
    thread.join();
}
JAC
neojac build stall.jac -o stall
timeout 15 ./stall read ; echo $?     # main ticks five times, releases, exit 0
timeout 15 ./stall flock; echo $?     # "thread: calling flock", then nothing; exit 124
```

Run 2026-11-30. Also run: two threads each taking and releasing the lock 40 times with a blocking `flock` never finish (with or without allocation between), and finish when each tries `LOCK_EX | LOCK_NB` and sleeps a millisecond on `BlockingIOError`. Not run: `lockf`, `fcntl.fcntl` with `F_SETLKW`, other blocking calls.

## Expected
`neojac docs library/posix` lists `flock` in the native `fcntl` module on Linux with nothing said about threads; CPython's releases other threads while it waits. A blocking call should stop only the thread that makes it.

## Workaround
Ask for the lock with `LOCK_NB` and sleep between tries (`WORKAROUND(GAP-063)` in `plugins/linkauth/impl/ledger.impl.jac`).

## Cause
Guess: the runtime does not let other threads run while this call is in the system. Not checked.

## Rechecks
- 2026-12-01 neojac 0.5.7: still-open. stall read exits 0 after five ticks; stall flock prints 'thread: calling flock' and nothing more, exit 124 at 15 s
