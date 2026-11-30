import from stdjac { allroots }

def missing_bookmark -> ApiReply {
    return reply_detail(404, "No Bookmark matches the given query.");
}

# The query values every list of bookmarks takes, whoever's they are.
def query_filter(call: ApiCall) -> BookmarkFilter {
    return BookmarkFilter(
        text=query_value(call, "q"),
        unread=query_value(call, "unread", "off"),
        sort=query_value(call, "sort", "added_desc"),
        added_since=query_value(call, "added_since"),
        modified_since=query_value(call, "modified_since"),
    );
}

def filter_of(call: ApiCall, owner: Root, archived: bool) -> BookmarkFilter {
    narrowing = with_search_settings(query_filter(call), profile_of(owner));
    narrowing.archived = archived;
    narrowing.shared = query_value(call, "shared", "off");
    return narrowing;
}

def page_reply(call: ApiCall, route: str, found: list[Bookmark]) -> ApiReply {
    window = window_of(call);
    rows = [bookmark_json(b, call.origin) for b in shown_by(window, found)];
    return reply_json(200, page_of(call, route, window, len(found), rows));
}

def list_reply(call: ApiCall, owner: Root, archived: bool) -> ApiReply {
    found = search_bookmarks(owner, filter_of(call, owner, archived));
    return page_reply(call, "bookmarks/archived" if archived else "bookmarks", found);
}

# UNTESTED(GAP-035): allroots() is empty in `neojac test`, and no API turns sharing on, so this has never run.
def sharing_owners(public_only: bool) -> list[Root] {
    owners: list[Root] = [];
    for candidate in allroots() {
        profile = find_profile(candidate);
        if profile is not None
            and profile.enable_sharing
            and (profile.enable_public_sharing or not public_only)
        {
            owners.append(candidate);
        }
    }
    return owners;
}

impl shared_route(call: ApiCall, public_only: bool) -> ApiReply {
    if call.method != "GET" {
        return reply_not_allowed(call.method);
    }
    narrowing = query_filter(call);
    narrowing.shared = "yes";
    return page_reply(
        call, "bookmarks/shared", search_many(sharing_owners(public_only), narrowing)
    );
}

def refused(reading: DraftReading) -> ApiReply {
    return reply_field_errors(reading.errors);
}

def create_reply(call: ApiCall, owner: Root) -> ApiReply {
    given = body_object(call);
    if given is None {
        return reply_bad_body(call.body);
    }
    reading = read_draft(given, BookmarkDraft(url=""), True);
    if reading.errors {
        return refused(reading);
    }
    made = create_bookmark(owner, reading.draft);
    if "disable_html_snapshot" not in call.query and not assets_of(made) {
        ask_for_snapshot(owner, made);
    }
    if "disable_scraping" not in call.query {
        enhance_with_website_metadata(made);
    }
    return reply_json(201, bookmark_json(made, call.origin));
}

def has_other_with_url(owner: Root, bookmark: Bookmark, url: str) -> bool {
    return any([b.url == url and b is not bookmark for b in list_bookmarks(owner)]);
}

def change_reply(call: ApiCall, owner: Root, bookmark: Bookmark) -> ApiReply {
    given = body_object(call);
    if given is None {
        return reply_bad_body(call.body);
    }
    reading = read_draft(given, draft_of(bookmark), call.method == "PUT");
    if not reading.errors and has_other_with_url(owner, bookmark, reading.draft.url) {
        reading.errors["url"] = ["A bookmark with this URL already exists."];
    }
    if reading.errors {
        return refused(reading);
    }
    return reply_json(
        200, bookmark_json(update_bookmark(owner, bookmark, reading.draft), call.origin)
    );
}

def one_reply(call: ApiCall, owner: Root, bookmark: Bookmark) -> ApiReply {
    if call.method == "GET" {
        return reply_json(200, bookmark_json(bookmark, call.origin));
    }
    if call.method == "PUT" or call.method == "PATCH" {
        return change_reply(call, owner, bookmark);
    }
    if call.method == "DELETE" {
        delete_bookmark(bookmark);
        return reply_empty(204);
    }
    return reply_not_allowed(call.method);
}

# The paths under one bookmark: itself, its assets, and the two that move it between the lists.
def under_bookmark(call: ApiCall, owner: Root) -> ApiReply {
    below = call.segments[2:];
    moves = below == ["archive"] or below == ["unarchive"];
    if below and below[0] != "assets" and not moves {
        return reply_not_found();
    }
    # A wrong method is refused before the bookmark is looked for.
    if moves and call.method != "POST" {
        return reply_not_allowed(call.method);
    }
    found = find_bookmark(owner, id_in_path(call.segments[1]));
    if found is None {
        return missing_bookmark();
    }
    if not below {
        return one_reply(call, owner, found);
    }
    if moves {
        set_archived(found, below == ["archive"]);
        return reply_empty(204);
    }
    return assets_route(call, found, below[1:]);
}

impl bookmarks_route(call: ApiCall, owner: Root) -> ApiReply {
    if len(call.segments) == 1 {
        if call.method == "GET" {
            return list_reply(call, owner, False);
        }
        if call.method == "POST" {
            return create_reply(call, owner);
        }
        return reply_not_allowed(call.method);
    }
    if len(call.segments) == 2 {
        if call.segments[1] == "archived" {
            return list_reply(call, owner, True)
                if call.method == "GET"
                else reply_not_allowed(call.method);
        }
        if call.segments[1] == "shared" {
            return shared_route(call, False);
        }
        if call.segments[1] == "check" {
            return check_route(call, owner);
        }
    }
    return under_bookmark(call, owner);
}
