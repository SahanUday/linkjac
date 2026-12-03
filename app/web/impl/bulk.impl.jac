impl chosen_bookmarks(
    ids: list[int], across: bool, q: str, archived: bool, sort: str, shared: str, unread: str
) -> list[Bookmark] {
    if across {
        return matches_of(q, archived, sort, shared, unread);
    }
    found: list[Bookmark] = [];
    for bookmark_id in ids {
        bookmark = find_bookmark(root, bookmark_id);
        if bookmark is not None and bookmark not in found {
            found.append(bookmark);
        }
    }
    return found;
}

impl refresh_from_website(bookmark: Bookmark) {
    found = load_website_metadata(bookmark.url);
    if found.title {
        bookmark.title = found.title;
    }
    if found.description {
        bookmark.description = found.description;
    }
    touch(bookmark);
}

impl bulk_edit(
    action: str,
    ids: list[int],
    across: bool,
    q: str,
    archived: bool,
    sort: str,
    shared: str,
    unread: str,
    tags: str,
) -> int {
    targets = chosen_bookmarks(ids, across, q, archived, sort, shared, unread);
    if action == "refresh" {
        for bookmark in targets {
            refresh_from_website(bookmark);
        }
        return len(targets);
    }
    if action == "snapshot" {
        for bookmark in targets {
            request_snapshot(root, bookmark);
        }
        return len(targets);
    }
    return change_bookmarks(root, action, targets, tags.replace(" ", ","));
}
