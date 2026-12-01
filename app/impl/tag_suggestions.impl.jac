glob most_offered: int = 5,
     longest_name: int = 64,
     most_sent: int = 500,
     not_offered: str = "Tag suggestions are not turned on.",
     no_address: str = "Enter the page's address first.",
     not_answered: str = "No suggestions: the model could not be asked.";

impl offered_names(proposed: list[str], existing: list[str], typed: list[str]) -> list[str] {
    spelled = {name_key(name): name for name in existing};
    seen = {name_key(name) for name in typed};
    found: list[str] = [];
    for answer in proposed {
        for name in parse_tag_string(answer.replace("#", "")) {
            key = name_key(name);
            # A line break or a tab would split the name in the field it is put into.
            if key in seen or len(name) > longest_name or len(name.split()) != 1 {
                continue;
            }
            seen.add(key);
            found.append(spelled.get(key, name));
        }
    }
    return found[:most_offered];
}

impl suggestions_offered -> bool {
    return os.environ.get("LINKJAC_TAG_SUGGESTIONS", "") in ["True", "true", "1"];
}

impl suggest_tags(url: str, title: str, description: str, tag_string: str) -> Suggestions {
    if not suggestions_offered() {
        return Suggestions(problem=not_offered);
    }
    address = url.strip();
    if not is_valid_url(address) {
        return Suggestions(problem=no_address);
    }
    existing = [tag.name for tag in list_tags(root)];
    try {
        proposed = propose_tags(address, title, description, existing[:most_sent]);
    } except ByError as fault {
        # The detail names the provider's reply, which is for the server's owner, not the page.
        # WORKAROUND(GAP-068): ByError says why only in its message, so every cause gets one answer.
        print(f"tag suggestions: {fault}", flush=True);
        return Suggestions(problem=not_answered);
    }
    return Suggestions(tags=offered_names(proposed, existing, tag_string.split()));
}
