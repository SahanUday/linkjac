impl BookmarkRow(
    item: ListedBookmark,
    sharing: bool,
    on_archive: Callable[[int, bool], Coroutine[any, any, None]],
    on_ask: any,
    tag_address: Callable[[str], str],
) -> JsxElement {
    return <li>
        <a href={item.url}>{item.title or item.url}</a>
        <span>
            {[
                <span key={n}><a href={tag_address(n)}>{"#" + n}</a>{" "}</span>
                for n in item.tag_names
            ]}
        </span>
        <p>{item.description}</p>
        <a href={"/bookmarks/" + str(item.id) + "/edit"}>Edit</a>
        {" "}
        <button type="button" onClick={lambda { on_archive(item.id, not item.is_archived) }}>
            {"Unarchive" if item.is_archived else "Archive"}
        </button>
        {" "}
        <button type="button" onClick={lambda { on_ask("remove", item.id); }}>Remove</button>
        {[
            <button key="read" type="button" onClick={lambda { on_ask("read", item.id); }}>
                Unread
            </button>
            for _ in range(1)
            if item.unread
        ]}
        {[
            <button key="unshare" type="button" onClick={lambda { on_ask("unshare", item.id); }}>
                Shared
            </button>
            for _ in range(1)
            if item.shared and sharing
        ]}
    </li>;
}

impl tag_query(q: str, name: str) -> str {
    depth = 0;
    quoted = False;
    word = "";
    has_or = False;
    for ch in q + " " {
        if ch == "\"" {
            quoted = not quoted;
        }
        if not quoted and ch == "(" {
            depth += 1;
        } elif not quoted and ch == ")" {
            depth -= 1;
        }
        if depth == 0 and not quoted and ch not in " ()" {
            word += ch;
        } else {
            if word.lower() == "or" {
                has_or = True;
            }
            word = "";
        }
    }
    base = "(" + q + ")" if has_or else q;
    return (base + " #" + name).strip();
}

impl list_address(
    base: str, q: str, chosen: SearchChoices, saved: SearchChoices, number: int
) -> str {
    parts: list[str] = [];
    if q != "" {
        parts.append("q=" + encodeURIComponent(q));
    }
    if chosen.sort != saved.sort {
        parts.append("sort=" + chosen.sort);
    }
    if chosen.shared != saved.shared {
        parts.append("shared=" + chosen.shared);
    }
    if chosen.unread != saved.unread {
        parts.append("unread=" + chosen.unread);
    }
    if number > 0 {
        parts.append("page=" + str(number));
    }
    return base + ("?" + "&".join(parts) if len(parts) > 0 else "");
}

impl BookmarkList(archived: bool = False) -> JsxElement {
    has data: ListPage = ListPage();
    has ready: bool = False;
    has asking: str = "";
    has asked: int = 0;
    has version: int = 0;
    (params, setParams) = useSearchParams();
    q = params.get("q") or "";
    number = int(params.get("page") or "1");
    sort_asked = params.get("sort") or "";
    shared_asked = params.get("shared") or "";
    unread_asked = params.get("unread") or "";
    base = "/bookmarks/archived" if archived else "/bookmarks";
    heading = "Archived bookmarks" if archived else "Bookmarks";
    chosen = data.chosen or SearchChoices();
    saved = data.saved or SearchChoices();

    async can with [q, number, archived, version, sort_asked, shared_asked, unread_asked] entry {
        if await sign_in() {
            got = await bookmark_page(q, number, archived, sort_asked, shared_asked, unread_asked);
            data = got;
            ready = True;
        }
    }

    def tag_link(name: str) -> str {
        return list_address(base, tag_query(q, name), chosen, saved, 0);
    }

    async def change_archive(bookmark_id: int, wanted: bool) {
        await archive_bookmark(bookmark_id, wanted);
        version += 1;
    }

    def ask(kind: str, bookmark_id: int) {
        asking = kind;
        asked = bookmark_id;
    }

    async def confirm_asked {
        if asking == "remove" {
            await remove_bookmark(asked);
        } elif asking == "read" {
            await mark_bookmark_read(asked);
        } else {
            await unshare_bookmark(asked);
        }
        asking = "";
        version += 1;
    }

    def apply_choices(sort: str, shared: str, unread: str) {
        navigate(
            list_address(base, q, SearchChoices(sort=sort, shared=shared, unread=unread), saved, 0)
        );
    }

    async def save_choices(sort: str, shared: str, unread: str) {
        await save_search_preferences(sort, shared, unread);
        picked = SearchChoices(sort=sort, shared=shared, unread=unread);
        navigate(list_address(base, q, picked, picked, 0));
        version += 1;
    }

    questions = {"remove": "Are you sure?", "read": "Mark as read?", "unshare": "Unshare?"};

    return <main aria-label={heading}>
        <SiteNav />
        <h1>{heading}</h1>
        <search>
            <form method="get" action={base}>
                <input
                    type="search"
                    name="q"
                    aria-label="Search for words or #tags"
                    defaultValue={q}
                />
                <button type="submit">Search</button>
            </form>
        </search>
        <SearchPreferences
            key={chosen.sort + "/" + chosen.shared + "/" + chosen.unread}
            sort={chosen.sort}
            shared={chosen.shared}
            unread={chosen.unread}
            on_apply={apply_choices}
            on_save={save_choices}
        />
        <section aria-label="Bookmark list">
            <ul>
                {[
                    <BookmarkRow
                        key={i.id}
                        item={i}
                        sharing={data.sharing}
                        on_archive={change_archive}
                        on_ask={ask}
                        tag_address={tag_link}
                    />
                    for i in data.items
                ]}
            </ul>
            {[
                <div key="empty">
                    <p>You have no bookmarks yet</p>
                    <p>
                        You can get started by adding bookmarks, importing your existing bookmarks or configuring the browser extension or the bookmarklet.
                    </p>
                </div>
                for _ in range(1)
                if ready and len(data.items) == 0
            ]}
            {[
                <ul key="pages">
                    <li>
                        <a
                            href={list_address(base, q, chosen, saved, number - 1) if number > 1 else "#"}
                        >Previous</a>
                    </li>
                    {[
                        <li key={"p" + str(n)}>
                            <a href={list_address(base, q, chosen, saved, n)}>{str(n)}</a>
                        </li>
                        for n in range(1, data.pages + 1)
                    ]}
                    <li>
                        <a
                            href={list_address(base, q, chosen, saved, number + 1) if number < data.pages else "#"}
                        >Next</a>
                    </li>
                </ul>
                for _ in range(1)
                if len(data.items) > 0
            ]}
        </section>
        <section aria-label="Tags">
            <h2>Tags</h2>
            {[
                <span key={t.name}><a href={tag_link(t.name)}>{t.name}</a>{" "}</span>
                for t in data.tags
            ]}
        </section>
        {[
            <ConfirmRemoval
                key="ask"
                question={questions[asking]}
                on_cancel={lambda { asking = ""; }}
                on_confirm={confirm_asked}
            />
            for _ in range(1)
            if asking != ""
        ]}
    </main>;
}
