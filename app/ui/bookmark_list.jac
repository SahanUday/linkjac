import from "@jac/runtime" { sign_in, useSearchParams, navigate }
def:pub BookmarkRow(
    item: ListedBookmark,
    sharing: bool,
    on_archive: Callable[[int, bool], Coroutine[any, any, None]],
    on_ask: any,
    tag_address: Callable[[str], str],
    selecting: bool,
    selected: bool,
    on_select: any,
) -> JsxElement;
def tag_query(q: str, name: str) -> str;
def list_address(
    base: str, q: str, chosen: SearchChoices, saved: SearchChoices, number: int
) -> str;
def:pub BookmarkList(archived: bool = False) -> JsxElement;
