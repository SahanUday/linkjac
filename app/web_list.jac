obj ListedBookmark {
    has id: int = 0,
        url: str = "",
        title: str = "",
        description: str = "",
        tag_names: list[str] = [],
        is_archived: bool = False;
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
        total: int = 0;
}

def:prot bookmark_page(q: str, page: int, archived: bool = False) -> ListPage;
def tags_of_matches(found: list[Bookmark]) -> list[ListedTag];
