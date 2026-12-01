obj PageWindow {
    has limit: int,
        offset: int;
}

def window_of(call: ApiCall) -> PageWindow;
def shown_by[T](window: PageWindow, found: list[T]) -> list[T];
def page_of(
    call: ApiCall, route: str, window: PageWindow, count: int, results: list[dict[str, any]]
) -> dict[str, any];
