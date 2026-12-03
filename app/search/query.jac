import from datetime { datetime }

glob __all__: list[str] = ["BookmarkDraft", "create_bookmark", "set_archived"];

obj ParsedQuery {
    has terms: list[str] = [],
        tag_names: list[str] = [],
        untagged: bool = False,
        unread: bool = False;
}

obj BookmarkFilter {
    has text: str = "",
        archived: bool = False,
        unread: str = "off",
        shared: str = "off",
        sort: str = "added_desc",
        added_since: str = "",
        modified_since: str = "",
        legacy: bool = False,
        lax: bool = False;
}

def with_search_settings(narrowing: BookmarkFilter, profile: UserProfile) -> BookmarkFilter;
def parse_query_string(text: str) -> ParsedQuery;
def search_many(owners: list[Root], narrowing: BookmarkFilter) -> list[Bookmark];
def search_bookmarks(owner: Root, narrowing: BookmarkFilter) -> list[Bookmark];
def refuses_choice(choice: str, flag: bool) -> bool;
def passes_flags(bookmark: Bookmark, narrowing: BookmarkFilter) -> bool;
def matches_legacy(bookmark: Bookmark, parsed: ParsedQuery) -> bool;
def not_after(limit: str, stamp: datetime) -> bool;
def title_key(bookmark: Bookmark) -> str;
def added_key(bookmark: Bookmark) -> datetime;
def modified_key(bookmark: Bookmark) -> datetime;
def in_order(found: list[Bookmark], order: str) -> list[Bookmark];
