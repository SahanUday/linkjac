impl page(*rest: str) -> JsxPage {
    if len(rest) == 1 and rest[0] == "archived" {
        return <BookmarkList archived={True} />;
    }
    if len(rest) == 2 and rest[1] == "edit" {
        return <EditBookmark bookmark_id={int(rest[0])} />;
    }
    return <BookmarkList />;
}
