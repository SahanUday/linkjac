---
id: GAP-062
title: neojac build --release makes a pbkdf2_hmac loop twice as slow as the default build, though help calls it faster code
kind: bug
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
The same loop built with `--release` takes 2.6 s per hash, twice the default build's 1.3 s (see GAP-061 for how both compare with CPython).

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
`neojac help build` describes `--release` as "Inline more across modules: faster code".

## Workaround
None needed: the port is built without `--release`.

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: still-open. same program with --release: 3.45 to 3.58 s a hash, against 1.67 s default
