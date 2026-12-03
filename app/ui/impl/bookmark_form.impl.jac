impl BookmarkForm(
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
) -> JsxElement {
    has url: str = url0;
    has tag_string: str = tags0;
    has title: str = title0;
    has description: str = description0;
    has notes: str = notes0;
    has unread: bool = unread0;
    has shared: bool = shared0;
    has url_error: str = "";

    async def save(e: any) {
        e.preventDefault();
        result = await save_bookmark(
            bookmark_id, url, title, description, notes, tag_string, unread, shared
        );
        if result.saved {
            navigate("/bookmarks");
        } else {
            url_error = result.url_error;
        }
    }

    def add_tag(name: str) {
        tag_string = (tag_string.strip() + " " + name).strip();
    }

    return <form onSubmit={save} className="stack">
        <label htmlFor="id_url">URL</label>
        <input
            id="id_url"
            required={True}
            value={url}
            onInput={lambda (e: any) { url = e.target.value; }}
        />
        {[
            <ul key="e" className="errors"><li>{url_error}</li></ul>
            for _ in range(1)
            if url_error != ""
        ]}
        <label htmlFor="id_tags">Tags</label>
        <input
            id="id_tags"
            value={tag_string}
            onInput={lambda (e: any) { tag_string = e.target.value; }}
        />
        <p className="hint">
            Enter any number of tags separated by space and without the hash (#). If a tag does not exist it will be automatically created.
        </p>
        <SuggestedTags
            url={url}
            title={title}
            description={description}
            tag_string={tag_string}
            on_pick={add_tag}
        />
        <label htmlFor="id_title">Title</label>
        <input id="id_title" value={title} onInput={lambda (e: any) { title = e.target.value; }} />
        <label htmlFor="id_description">Description</label>
        <textarea
            id="id_description"
            value={description}
            onInput={lambda (e: any) { description = e.target.value; }}
        />
        <details open={notes0 != ""}>
            <summary>Notes</summary>
            <textarea
                aria-label="Notes"
                value={notes}
                onInput={lambda (e: any) { notes = e.target.value; }}
            />
            <p className="hint">Additional notes, supports Markdown.</p>
        </details>
        <label className="check"><input
                type="checkbox"
                checked={unread}
                onChange={lambda (e: any) { unread = e.target.checked; }}
            />
            Mark as unread
        </label>
        <p className="hint">
            Unread bookmarks can be filtered for, and marked as read after you had a chance to look at them.
        </p>
        {[
            <div key="share">
                <label className="check"><input
                        type="checkbox"
                        checked={shared}
                        onChange={lambda (e: any) { shared = e.target.checked; }}
                    />
                    Share
                </label>
                <p className="hint">
                    {"Share this bookmark with other registered users and anonymous users."
                        if public0
                        else "Share this bookmark with other registered users."}
                </p>
            </div>
            for _ in range(1)
            if sharing0
        ]}
        <div className="buttons">
            <button type="submit" className="primary">Save</button>
            <a href="/bookmarks">Cancel</a>
        </div>
    </form>;
}
