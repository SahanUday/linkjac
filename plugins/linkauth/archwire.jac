graph layers {
    layer secrets_kept { passwords; }

    layer records { ledger; }

    layer auth { keyring; }
}

graph import {
    edge Stores: records --> auth;
    edge Hashes: secrets_kept --> auth;

    passwords ++> keyring { hash_password, password_matches }
    ledger ++> keyring { Ledger, User, ApiToken, LoginSession, new_key, digest }
}
