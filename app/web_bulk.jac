glob __all__: list[str] = ["BookmarkDraft", "create_bookmark", "tag_names_of"];
def:prot bulk_edit(
    action: str,
    ids: list[int],
    across: bool,
    q: str,
    archived: bool,
    sort: str,
    shared: str,
    unread: str,
    tags: str,
) -> int;
def chosen_bookmarks(
    ids: list[int], across: bool, q: str, archived: bool, sort: str, shared: str, unread: str
) -> list[Bookmark];
def refresh_from_website(bookmark: Bookmark);
