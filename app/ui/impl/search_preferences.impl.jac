impl SearchPreferences(
    sort: str,
    shared: str,
    unread: str,
    on_apply: any,
    on_save: Callable[[str, str, str], Coroutine[any, any, None]],
) -> JsxElement {
    has open: bool = False;
    has next_sort: str = sort;
    has next_shared: str = shared;
    has next_unread: str = unread;
    sorts = [
        ["added_asc", "Added ↑"],
        ["added_desc", "Added ↓"],
        ["modified_asc", "Modified ↑"],
        ["modified_desc", "Modified ↓"],
        ["title_asc", "Title ↑"],
        ["title_desc", "Title ↓"],
    ];
    sharing_filters = [["off", "Off"], ["yes", "Shared"], ["no", "Unshared"]];
    reading_filters = [["off", "Off"], ["yes", "Unread"], ["no", "Read"]];

    def apply(e: any) {
        e.preventDefault();
        on_apply(next_sort, next_shared, next_unread);
    }

    return <div className="preferences">
        <button
            type="button"
            aria-label="Search preferences"
            onClick={lambda { open = not open; }}
        >Preferences</button>
        {[
            <form key="menu" onSubmit={apply} className="stack panel">
                <label htmlFor="id_sort">Sort by</label>
                <select
                    id="id_sort"
                    value={next_sort}
                    onChange={lambda (e: any) { next_sort = e.target.value; }}
                >{[<option key={s[0]} value={s[0]}>{s[1]}</option> for s in sorts]}</select>
                <div role="radiogroup" className="choice" aria-labelledby="search-shared-label">
                    <span id="search-shared-label">Shared filter</span>
                    {[
                        <label key={f[0]} className="check">
                            <input
                                type="radio"
                                name="shared"
                                value={f[0]}
                                checked={next_shared == f[0]}
                                onChange={lambda (e: any) { next_shared = e.target.value; }}
                            />
                            {f[1]}
                        </label>
                        for f in sharing_filters
                    ]}
                </div>
                <div role="radiogroup" className="choice" aria-labelledby="search-unread-label">
                    <span id="search-unread-label">Unread filter</span>
                    {[
                        <label key={f[0]} className="check">
                            <input
                                type="radio"
                                name="unread"
                                value={f[0]}
                                checked={next_unread == f[0]}
                                onChange={lambda (e: any) { next_unread = e.target.value; }}
                            />
                            {f[1]}
                        </label>
                        for f in reading_filters
                    ]}
                </div>
                <button type="submit">Apply</button>
                <button
                    type="button"
                    onClick={lambda { on_save(next_sort, next_shared, next_unread) }}
                >Save as default</button>
            </form>
            for _ in range(1)
            if open
        ]}
    </div>;
}
