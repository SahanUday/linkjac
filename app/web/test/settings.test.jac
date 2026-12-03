test "saving the search preferences keeps the three choices, and a missing one as its default" {
    assert save_search_preferences("title_desc", "yes", "no");
    assert profile_of(root).search_preferences == {
        "sort": "title_desc",
        "shared": "yes",
        "unread": "no",
    };
    assert save_search_preferences("", "", "");
    assert profile_of(root).search_preferences == {
        "sort": "added_desc",
        "shared": "off",
        "unread": "off",
    };
}

test "the sharing switch is the caller's own" {
    assert change_profile(False, True, True) and profile_of(root).enable_sharing;
    assert change_profile(False, True) and not profile_of(root).enable_sharing;
}
