test "only the transport's own word marks a request" {
    claimed = {"x-linkjac-api": "yes", "X-Linkjac-Api": "yes", "authorization": "Token k"};
    assert marked_headers(claimed, False) == {"authorization": "Token k"};
    assert not marked_for_api(marked_headers(claimed, False));
    assert marked_for_api(marked_headers({}, True));
    assert not marked_for_api({});
}
