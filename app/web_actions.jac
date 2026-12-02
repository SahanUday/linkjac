glob __all__: list[str] = ["BookmarkDraft", "create_bookmark"];
def:prot archive_bookmark(bookmark_id: int, archived: bool) -> bool;
def:prot remove_bookmark(bookmark_id: int) -> bool;
def:prot mark_bookmark_read(bookmark_id: int) -> bool;
def:prot unshare_bookmark(bookmark_id: int) -> bool;
