def seeded(url: str, tags: str = "") -> Bookmark {
    return create_bookmark(root, BookmarkDraft(url=url, title=url, tag_string=tags));
}

test "archiving, reading and sharing set one flag and move the changed date, and their opposites "
    "put it back" {
    made = create_bookmark(root, BookmarkDraft(url="https://be.example/flags", unread=True));
    before = made.date_modified;
    assert change_bookmarks(root, "archive", [made]) == 1 and made.is_archived;
    assert change_bookmarks(root, "read", [made]) == 1 and not made.unread;
    assert change_bookmarks(root, "share", [made]) == 1 and made.shared;
    assert made.date_modified >= before;
    change_bookmarks(root, "unarchive", [made]);
    change_bookmarks(root, "unread", [made]);
    change_bookmarks(root, "unshare", [made]);
    assert not made.is_archived and made.unread and not made.shared;
}

test "adding tags makes the missing ones, keeps the others and does not add one twice under "
    "another case" {
    made = seeded("https://be.example/tags", "keep");
    add_tags_to(root, made, "New,KEEP,Second");
    assert tag_names_of(made) == ["keep", "New", "Second"];
}

test "taking tags off ignores the case, keeps the rest, and makes a tag nobody had" {
    made = seeded("https://be.example/untag", "a-tag,b-tag");
    take_tags_from(root, made, "A-TAG,never-had");
    assert tag_names_of(made) == ["b-tag"];
    assert find_tag(root, "never-had") is not None;
}

test "deleting removes the targets and no other bookmark" {
    gone = seeded("https://be.example/gone");
    kept = seeded("https://be.example/kept");
    assert change_bookmarks(root, "delete", [gone]) == 1;
    assert find_bookmark(root, gone.id) is None and find_bookmark(root, kept.id) is not None;
}
