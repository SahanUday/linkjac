glob __all__: list[str] = ["BookmarkDraft", "create_bookmark"];

obj ListedBookmark {
    has id: int = 0,
        url: str = "",
        title: str = "",
        description: str = "",
        tag_names: list[str] = [],
        is_archived: bool = False,
        unread: bool = False,
        shared: bool = False;
}

obj SearchChoices {
    has sort: str = "added_desc",
        shared: str = "off",
        unread: str = "off";
}

obj ListedTag {
    has name: str = "",
        count: int = 0;
}

obj ListPage {
    has items: list[ListedBookmark] = [],
        tags: list[ListedTag] = [],
        page: int = 1,
        pages: int = 1,
        total: int = 0,
        chosen: SearchChoices | None = None,
        saved: SearchChoices | None = None,
        sharing: bool = False,
        snapshots: bool = False;
}

def choices_of(profile: UserProfile, sort: str, shared: str, unread: str) -> SearchChoices;
def:prot bookmark_page(
    q: str, page: int, archived: bool = False, sort: str = "", shared: str = "", unread: str = ""
) -> ListPage;
def matches_of(q: str, archived: bool, sort: str, shared: str, unread: str) -> list[Bookmark];
def tags_of_matches(found: list[Bookmark]) -> list[ListedTag];
