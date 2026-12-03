test "the chosen bookmarks are the caller's among the ids, each once, and every match when across" {
    one = create_bookmark(root, BookmarkDraft(url="https://wb.example/one", tag_string="wb-t"));
    two = create_bookmark(root, BookmarkDraft(url="https://wb.example/two", tag_string="wb-t"));
    got = chosen_bookmarks([one.id, one.id, 999999], False, "", False, "", "", "");
    assert got == [one];
    every = chosen_bookmarks([one.id], True, "#wb-t", False, "", "", "");
    assert len(every) == 2 and one in every and two in every;
}

test "an action runs on the ids and on nothing else, and spaces separate the tag names" {
    one = create_bookmark(root, BookmarkDraft(url="https://wb.example/three"));
    two = create_bookmark(root, BookmarkDraft(url="https://wb.example/four"));
    assert bulk_edit("archive", [one.id], False, "", False, "", "", "", "") == 1;
    assert one.is_archived and not two.is_archived;
    bulk_edit("tag", [two.id], False, "", False, "", "", "", "wb-a wb-b");
    assert tag_names_of(two) == ["wb-a", "wb-b"];
}
