impl NewBookmark -> JsxElement {
    has loaded: bool = False;
    has unread: bool = False;
    has shared: bool = False;
    has sharing: bool = False;
    has public: bool = False;

    async can with entry {
        if await sign_in() {
            fields = await bookmark_fields(0);
            unread = fields.unread;
            shared = fields.shared;
            sharing = fields.sharing;
            public = fields.public;
            loaded = True;
        }
    }

    return <div>
        {[
            <BookmarkForm
                key="form"
                unread0={unread}
                shared0={shared}
                sharing0={sharing}
                public0={public}
            />
            for _ in range(1)
            if loaded
        ]}
    </div>;
}
