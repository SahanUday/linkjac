import html;

glob __all__: list[str] = ["BookmarkDraft", "create_bookmark", "set_archived", "read_epoch"];
def export_netscape(bookmarks: list[Bookmark]) -> str;
def bookmark_lines(bookmark: Bookmark) -> list[str];
