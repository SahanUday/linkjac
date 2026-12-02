import from datetime { datetime }

node Bookmark {
    has id: int,
        url: str,
        url_normalized: str,
        date_added: datetime,
        date_modified: datetime,
        title: str = "",
        description: str = "",
        notes: str = "",
        unread: bool = False,
        is_archived: bool = False,
        shared: bool = False,
        favicon_file: str = "";
}

node Asset {
    has id: int,
        date_created: datetime,
        asset_type: str = "snapshot",
        content_type: str = "",
        display_name: str = "New snapshot",
        status: str = "pending",
        file_size: int = 0,
        file: File | None = None;
}

edge Tagged: Bookmark --> Tag {}

edge HasAsset: Bookmark --> Asset {}

obj BookmarkDraft {
    has url: str,
        title: str = "",
        description: str = "",
        notes: str = "",
        unread: bool = False,
        shared: bool = False,
        is_archived: bool = False,
        tag_string: str = "";
}

def set_tags(owner: Root, bookmark: Bookmark, tag_string: str);
def find_existing(owner: Root, url: str) -> Bookmark | None;
def find_bookmark(owner: Root, bookmark_id: int) -> Bookmark | None;
def draft_of(bookmark: Bookmark) -> BookmarkDraft;
def create_bookmark(owner: Root, draft: BookmarkDraft) -> Bookmark;
def update_bookmark(owner: Root, bookmark: Bookmark, draft: BookmarkDraft) -> Bookmark;
def touch(bookmark: Bookmark);
def set_archived(bookmark: Bookmark, archived: bool) -> Bookmark;
def mark_read(bookmark: Bookmark) -> Bookmark;
def stop_sharing(bookmark: Bookmark) -> Bookmark;
def delete_bookmark(bookmark: Bookmark);
def list_bookmarks(owner: Root) -> list[Bookmark];
def tag_names_of(bookmark: Bookmark) -> list[str];
def tag_name_key(tag: Tag) -> str;
def tag_counts(owner: Root) -> dict[str, int];
