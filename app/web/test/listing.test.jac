test "a choice the address gives wins over the saved one, and what neither gives is the default" {
    mine = profile_of(root);
    mine.search_preferences = {"sort": "title_asc", "unread": "yes"};
    assert choices_of(mine, "", "", "")
        == SearchChoices(sort="title_asc", shared="off", unread="yes");
    assert choices_of(mine, "added_asc", "no", "off")
        == SearchChoices(sort="added_asc", shared="no", unread="off");
}

test "a profile that saved nothing gives the defaults" {
    mine = profile_of(root);
    mine.search_preferences = {};
    assert choices_of(mine, "", "", "") == SearchChoices();
}

test "the list is cut by the choices: title order ignoring case, then the unread filter" {
    one = create_bookmark(
        root, BookmarkDraft(url="https://wl.example/one", title="Banana", unread=True)
    );
    two = create_bookmark(root, BookmarkDraft(url="https://wl.example/two", title="apple"));
    mine = profile_of(root);
    mine.search_preferences = {};
    got = bookmark_page("", 1, False, "title_asc", "", "");
    assert [i.title for i in got.items if i.id in [one.id, two.id]] == ["apple", "Banana"];
    narrow = bookmark_page("", 1, False, "title_asc", "", "yes");
    assert [i.id for i in narrow.items] == [one.id] and narrow.items[0].unread;
}
