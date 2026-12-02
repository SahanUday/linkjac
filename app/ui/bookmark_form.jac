import from "@jac/runtime" { navigate }
def:pub BookmarkForm(
    bookmark_id: int = 0,
    url0: str = "",
    tags0: str = "",
    title0: str = "",
    description0: str = "",
    notes0: str = "",
    unread0: bool = False,
    shared0: bool = False,
    sharing0: bool = False,
    public0: bool = False,
) -> JsxElement;
