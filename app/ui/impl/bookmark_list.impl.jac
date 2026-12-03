impl BookmarkRow(
    item: ListedBookmark,
    sharing: bool,
    on_archive: Callable[[int, bool], Coroutine[any, any, None]],
    on_ask: any,
    tag_address: Callable[[str], str],
    selecting: bool,
    selected: bool,
    on_select: any,
) -> JsxElement {
    return <li className="bookmark">
        {[
            <input
                key="pick"
                className="pick"
                type="checkbox"
                name="bookmark_id"
                value={str(item.id)}
                checked={selected}
                onChange={lambda (e: any) { on_select(item.id, e.target.checked); }}
            />
            for _ in range(1)
            if selecting
        ]}
        <a href={item.url} className="bookmark-title">{item.title or item.url}</a>
        <span className="bookmark-tags">
            {[
                <span key={n} className="tag"><a href={tag_address(n)}>{"#" + n}</a>{" "}</span>
                for n in item.tag_names
            ]}
        </span>
        <p className="description">{item.description}</p>
        <div className="actions">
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
                <button
                    key="unshare"
                    type="button"
                    onClick={lambda { on_ask("unshare", item.id); }}
                >
                Shared
            </button>
                for _ in range(1)
                if item.shared and sharing
            ]}
        </div>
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
    has bulk_open: bool = False;
    has bulk_action: str = "";
    has bulk_tags: str = "";
    has ticked: list[int] = [];
    has across: bool = False;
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
    options = bulk_action_options(archived, data.sharing, data.snapshots);
    codes = [o[0] for o in options];
    action_now = bulk_action if bulk_action in codes else codes[0];
    all_checked = len(data.items) > 0 and len([i for i in data.items if i.id not in ticked]) == 0;

    async can with [q, number, archived, version, sort_asked, shared_asked, unread_asked] entry {
        if await sign_in() {
            got = await bookmark_page(q, number, archived, sort_asked, shared_asked, unread_asked);
            data = got;
            ticked = [];
            across = False;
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

    def pick_one(bookmark_id: int, on: bool) {
        now = [p for p in ticked if p != bookmark_id] + ([bookmark_id] if on else []);
        ticked = now;
        if len([i for i in data.items if i.id not in now]) > 0 {
            across = False;
        }
    }

    def pick_all(on: bool) {
        ticked = [i.id for i in data.items] if on else [];
        if not on {
            across = False;
        }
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
        } elif asking == "bulk" {
            await bulk_edit(
                action_now,
                ticked,
                across,
                q,
                archived,
                sort_asked,
                shared_asked,
                unread_asked,
                bulk_tags,
            );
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

    questions = {
        "remove": "Are you sure?",
        "read": "Mark as read?",
        "unshare": "Unshare?",
        "bulk": "Are you sure?",
    };

    return <main aria-label={heading} className="page listing">
        <SiteNav />
        <h1>{heading}</h1>
        <div className="toolbar">
            <button type="button" title="Bulk edit" onClick={lambda { bulk_open = not bulk_open; }}>
                <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true">
                    <path d="M3 5h14M3 10h14M3 15h14" stroke="currentColor" fill="none" />
                </svg>
            </button>
            <search>
                <form method="get" action={base} className="search">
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
        </div>
        {[
            <BulkEditBar
                key="bulk"
                options={options}
                action={action_now}
                tags={bulk_tags}
                all_checked={all_checked}
                any_checked={len(ticked) > 0}
                across={across}
                total={data.total}
                on_action={lambda (v: str) { bulk_action = v; }}
                on_tags={lambda (v: str) { bulk_tags = v; }}
                on_all={pick_all}
                on_across={lambda (v: bool) { across = v; }}
                on_execute={lambda { asking = "bulk"; }}
            />
            for _ in range(1)
            if bulk_open
        ]}
        <section aria-label="Bookmark list">
            <ul className="bookmark-list">
                {[
                    <BookmarkRow
                        key={i.id}
                        item={i}
                        sharing={data.sharing}
                        on_archive={change_archive}
                        on_ask={ask}
                        tag_address={tag_link}
                        selecting={bulk_open}
                        selected={i.id in ticked}
                        on_select={pick_one}
                    />
                    for i in data.items
                ]}
            </ul>
            {[
                <div key="empty" className="empty">
                    <p>You have no bookmarks yet</p>
                    <p>
                        You can get started by adding bookmarks, importing your existing bookmarks or configuring the browser extension or the bookmarklet.
                    </p>
                </div>
                for _ in range(1)
                if ready and len(data.items) == 0
            ]}
            {[
                <ul key="pages" className="pagination">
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
        <section aria-label="Tags" className="tag-cloud">
            <h2>Tags</h2>
            {[
                <span key={t.name} className="tag">
                    <a href={tag_link(t.name)}>{t.name}</a>
                    {" "}
                </span>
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
