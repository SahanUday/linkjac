test "archiving and unarchiving a bookmark by its id" {
    made = create_bookmark(root, BookmarkDraft(url="https://wa.example/one"));
    assert archive_bookmark(made.id, True) and made.is_archived;
    assert archive_bookmark(made.id, False) and not made.is_archived;
}

test "removing a bookmark by its id takes it out, and an unknown id changes nothing" {
    made = create_bookmark(root, BookmarkDraft(url="https://wa.example/two"));
    assert remove_bookmark(made.id);
    assert find_bookmark(root, made.id) is None;
    assert not remove_bookmark(made.id) and not archive_bookmark(made.id, True);
}

test "marking a bookmark read and stopping its sharing by id, leaving the date it was changed alone" {
    made = create_bookmark(
        root, BookmarkDraft(url="https://wa.example/three", unread=True, shared=True)
    );
    changed = made.date_modified;
    assert mark_bookmark_read(made.id) and not made.unread and made.shared;
    assert unshare_bookmark(made.id) and not made.shared;
    assert made.date_modified == changed;
    assert not mark_bookmark_read(made.id + 1000) and not unshare_bookmark(made.id + 1000);
}
