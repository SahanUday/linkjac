# passwords

Passwords: a password turned into a salted hash, and a try held against it.

Tests of password hashing.

## hash_password

The text kept for `password`: the number of rounds, the salt and the PBKDF2-SHA256 hash.

## password_matches

Whether `password` is the one `kept` was made from; nothing matches an empty `kept` (an account with no usable password).
