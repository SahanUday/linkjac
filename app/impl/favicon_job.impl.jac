impl load_favicon(address: str, note: JobNote) -> tuple[str, bytes] {
    note("loading", address);
    with urllib.request.urlopen(address, timeout=10) as response {
        return (response.headers.get("Content-Type") or "", response.read());
    }
}
