impl SuggestedTags(
    url: str, title: str, description: str, tag_string: str, on_pick: any
) -> JsxElement {
    has offered: bool = False;
    has names: list[str] = [];
    has note: str = "";
    has asking: bool = False;

    async can with entry {
        offered = await suggestions_offered();
    }

    # Only a press asks: the page's address and texts leave the server for the model's provider.
    async def ask {
        asking = True;
        note = "";
        names = [];
        try {
            got = await suggest_tags(url, title, description, tag_string);
            names = got.tags;
            note = got.problem or ("" if len(got.tags) > 0 else "No new tags to suggest.");
        } except Exception {
            note = "No suggestions: the server did not answer.";
        }
        asking = False;
    }

    def pick(name: str) {
        on_pick(name);
        names = [n for n in names if n != name];
    }

    return <div>
        {[
            <div key="offer">
                <button type="button" disabled={asking} onClick={ask}>Suggest tags</button>
                {[
                    <button key={n} type="button" onClick={lambda { pick(n); }}>
                        {"Add tag " + n}
                    </button>
                    for n in names
                ]}
                <p role="status">{"Asking for suggestions..." if asking else note}</p>
            </div>
            for _ in range(1)
            if offered
        ]}
    </div>;
}
