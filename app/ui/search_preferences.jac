def:pub SearchPreferences(
    sort: str,
    shared: str,
    unread: str,
    on_apply: any,
    on_save: Callable[[str, str, str], Coroutine[any, any, None]],
) -> JsxElement;
