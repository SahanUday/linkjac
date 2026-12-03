test "a site's icon is named from its scheme and host, not its path" {
    assert favicon_base_name("http://127.0.0.1:9100/page?x=1") == "http_127_0_0_1";
    assert favicon_base_name("https://example.com/a/b") == "https_example_com";
}

test "the default provider is asked for the site's address" {
    assert "url=https://example.com&size=32" in provider_address("https://example.com/a");
}

test "an icon's type gives its extension as linkding's does" {
    assert mimetypes.guess_extension("image/x-icon") == ".ico";
    assert mimetypes.guess_extension("image/jpeg") == ".jpg";
    assert mimetypes.guess_extension("image/png; charset=binary") is None;
}
