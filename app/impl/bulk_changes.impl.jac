impl set_flag(bookmark: Bookmark, action: str) {
    if action == "archive" {
        bookmark.is_archived = True;
    } elif action == "unarchive" {
        bookmark.is_archived = False;
    } elif action == "read" {
        bookmark.unread = False;
    } elif action == "unread" {
        bookmark.unread = True;
    } elif action == "share" {
        bookmark.shared = True;
    } elif action == "unshare" {
        bookmark.shared = False;
    }
    touch(bookmark);
}

impl add_tags_to(owner: Root, bookmark: Bookmark, tag_string: str) {
    names = tag_names_of(bookmark);
    for name in parse_tag_string(tag_string) {
        called = find_or_make_tag(owner, name).name;
        if name_key(called) not in [name_key(n) for n in names] {
            names.append(called);
        }
    }
    set_tags(owner, bookmark, ",".join(names));
    touch(bookmark);
}

impl take_tags_from(owner: Root, bookmark: Bookmark, tag_string: str) {
    gone = [name_key(find_or_make_tag(owner, name).name) for name in parse_tag_string(tag_string)];
    kept = [n for n in tag_names_of(bookmark) if name_key(n) not in gone];
    set_tags(owner, bookmark, ",".join(kept));
    touch(bookmark);
}

impl change_bookmarks(
    owner: Root, action: str, targets: list[Bookmark], tag_string: str = ""
) -> int {
    for bookmark in targets {
        if action == "delete" {
            delete_bookmark(bookmark);
        } elif action == "tag" {
            add_tags_to(owner, bookmark, tag_string);
        } elif action == "untag" {
            take_tags_from(owner, bookmark, tag_string);
        } else {
            set_flag(bookmark, action);
        }
    }
    return len(targets);
}
