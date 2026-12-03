impl tags_of_matches(found: list[Bookmark]) -> list[ListedTag] {
    counts: dict[str, int] = {};
    for bookmark in found {
        for name in tag_names_of(bookmark) {
            counts[name] = counts.get(name, 0) + 1;
        }
    }
    return [ListedTag(name=n, count=counts[n]) for n in sorted(counts.keys(), key=name_key)];
}

impl choices_of(profile: UserProfile, sort: str, shared: str, unread: str) -> SearchChoices {
    kept = profile.search_preferences;
    return SearchChoices(
        sort=sort or kept.get("sort", "added_desc"),
        shared=shared or kept.get("shared", "off"),
        unread=unread or kept.get("unread", "off"),
    );
}

impl matches_of(q: str, archived: bool, sort: str, shared: str, unread: str) -> list[Bookmark] {
    profile = profile_of(root);
    chosen = choices_of(profile, sort, shared, unread);
    narrowing = BookmarkFilter(
        text=q, archived=archived, sort=chosen.sort, shared=chosen.shared, unread=chosen.unread
    );
    return search_bookmarks(root, with_search_settings(narrowing, profile));
}

impl bookmark_page(
    q: str, page: int, archived: bool = False, sort: str = "", shared: str = "", unread: str = ""
) -> ListPage {
    profile = profile_of(root);
    chosen = choices_of(profile, sort, shared, unread);
    found = matches_of(q, archived, sort, shared, unread);
    size = profile.items_per_page;
    pages = max(1, (len(found) + size - 1) // size);
    shown = min(max(page, 1), pages);
    window = found[(shown - 1) * size:shown * size];
    return ListPage(
        items=[
            ListedBookmark(
                id=b.id,
                url=b.url,
                title=b.title,
                description=b.description,
                tag_names=tag_names_of(b),
                is_archived=b.is_archived,
                unread=b.unread,
                shared=b.shared,
            )
            for b in window
        ],
        tags=tags_of_matches(found),
        page=shown,
        pages=pages,
        total=len(found),
        chosen=chosen,
        saved=choices_of(profile, "", "", ""),
        sharing=profile.enable_sharing,
        snapshots=snapshots_enabled(),
    );
}
