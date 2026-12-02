impl change_profile(
    enable_favicons: bool, enable_automatic_html_snapshots: bool, enable_sharing: bool = False
) -> bool {
    profile = profile_of(root);
    profile.enable_favicons = enable_favicons;
    profile.enable_automatic_html_snapshots = enable_automatic_html_snapshots;
    profile.enable_sharing = enable_sharing;
    return True;
}

impl save_search_preferences(sort: str, shared: str, unread: str) -> bool {
    profile_of(root).search_preferences = {
        "sort": sort or "added_desc",
        "shared": shared or "off",
        "unread": unread or "off",
    };
    return True;
}
