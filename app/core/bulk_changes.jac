glob __all__: list[str] = ["BookmarkDraft", "create_bookmark", "find_bookmark", "find_tag"];
def change_bookmarks(
    owner: Root, action: str, targets: list[Bookmark], tag_string: str = ""
) -> int;
def add_tags_to(owner: Root, bookmark: Bookmark, tag_string: str);
def take_tags_from(owner: Root, bookmark: Bookmark, tag_string: str);
def set_flag(bookmark: Bookmark, action: str);
