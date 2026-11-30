graph layers {
    """What the transport and the auth plugin both read in a request's headers."""
    layer header { words | api_mark; }
}
