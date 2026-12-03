# address_guard

Address guard: which hosts a user's address may lead to, decided the way linkding decides it: public addresses and those an allow list names.

Tests of the address guard: the cases of linkding's own tests (bookmarks/tests/test_http_client.py) that need no network.

## AllowList

What LD_ALLOWED_INTERNAL_HOSTS allows: everything, host names (a leading dot takes subdomains too) and address ranges.

## read_allow_list

The allow list written as `text`: comma-separated names, addresses, ranges or `*`.

## is_public

Whether `address` is publicly routable.

## checked_addresses

The addresses a connection to `host` may be opened to, or None when the host may not be fetched from or does not resolve.

A scoped address (fe80::1%eth0) is judged without its zone.

## embedding_or_local

IPv6 ranges that count as global but embed an IPv4 address or only mean something on a local network (linkding's list).
