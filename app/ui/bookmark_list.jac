import from "@jac/runtime" { sign_in, useSearchParams }
def:pub BookmarkRow(
    item: ListedBookmark,
    on_archive: Callable[[int, bool], Coroutine[any, any, None]],
    on_remove: any,
) -> JsxElement;
def page_href(base: str, q: str, number: int) -> str;
def:pub BookmarkList(archived: bool = False) -> JsxElement;
