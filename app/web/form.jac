obj SaveResult {
    has saved: bool = False,
        url_error: str = "";
}

obj BookmarkFields {
    has found: bool = False,
        url: str = "",
        title: str = "",
        description: str = "",
        notes: str = "",
        tag_string: str = "",
        unread: bool = False,
        shared: bool = False,
        sharing: bool = False,
        public: bool = False;
}

def:prot bookmark_fields(bookmark_id: int) -> BookmarkFields;
def:prot save_bookmark(
    bookmark_id: int,
    url: str,
    title: str,
    description: str,
    notes: str,
    tag_string: str,
    unread: bool,
    shared: bool = False,
) -> SaveResult;
