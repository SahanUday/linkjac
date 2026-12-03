import hashlib;

impl profile_of(owner: Root) -> UserProfile {
    found = find_profile(owner);
    if found is not None {
        return found;
    }
    return owner ++> UserProfile();
}

impl set_custom_css(profile: UserProfile, css: str) {
    profile.custom_css = css;
    profile.custom_css_hash = hashlib.md5(css.encode("utf-8")).hexdigest() if css else "";
}

impl find_profile(owner: Root) -> UserProfile | None {
    found = [owner --> [?:UserProfile]];
    return found[0] if found else None;
}
