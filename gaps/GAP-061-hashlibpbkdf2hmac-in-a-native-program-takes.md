---
id: GAP-061
title: hashlib.pbkdf2_hmac in a native program takes about seven times as long as CPython's: one sign-in hash of 600000 rounds costs 1.3 s
kind: limitation
severity: minor
status: open
area: compiler
milestone: M6
found: 2026-11-30
neojac: 0.4.0
command: neojac build pbk.jac -o pbk && ./pbk
code:
---

## Symptom
One `hashlib.pbkdf2_hmac("sha256", ...)` of 600000 rounds takes about 1.3 s in a program built by `neojac build`, about seven times CPython's 0.17 to 0.22 s on the same machine. In the port this is the cost of every sign-in, of every `create_token`, `delete_token` and `add_user` (two hashes for `add_user`), and of every refused attempt.

## Repro
```sh
neojac --version                      # neojac 0.4.0 (linux-x86_64, bdb6b2746f64)
mkdir gap061 && cd gap061
printf '[project]\nname = "gap061"\narchwire = false\n\n[check.lint]\nignore = ["strip-comments", "strip-docstrings"]\n' > jac.toml
cat > pbk.jac <<'JAC'
"""The time of one PBKDF2-SHA256 hash of 600000 rounds."""

import time;
import hashlib;

with entry {
    for _ in range(3) {
        start = time.time();
        out = hashlib.pbkdf2_hmac("sha256", b"p" * 10, b"salt", 600000);
        print(round(time.time() - start, 3), "s", out.hex()[:16]);
    }
}
JAC
neojac build pbk.jac -o pbk && ./pbk
neojac build pbk.jac -o pbkr --release && ./pbkr
python3 -c 'import hashlib,time; t=time.time(); out=hashlib.pbkdf2_hmac("sha256",b"p"*10,b"salt",600000); print(round(time.time()-t,3),"s",out.hex()[:16])'
```

Run 2026-11-30 on a 12-core x86_64 WSL2 machine, one thread, all three printing the same digest (`2553b3db90db331e...`):

| Build | Seconds per hash |
|---|---|
| `neojac build` | 1.41, 1.25, 1.28 |
| `neojac build --release` | 2.62, 2.62, 2.61 |
| CPython (OpenSSL) | 0.17, 0.22 |

Not run: other hashes, `scrypt`, arm64, another machine.

## Expected
`neojac docs library/hashlib` says the algorithms are written in Jac, so that no OpenSSL is linked, and that `pbkdf2_hmac` is there with CPython's checks; it says nothing about speed. A password hash is chosen by its cost to an attacker, so a library that is several times slower than the common one makes a server pay that factor on every sign-in without making a stolen hash any harder to try.

## Workaround
None. The rounds stay at 600000 (lowering them would weaken the stored hashes against anyone using a faster implementation).

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: still-open. pbkdf2_hmac 600000 rounds: 1.67 to 2.75 s a hash in a default build, CPython 0.23 to 0.25 s on the same machine
