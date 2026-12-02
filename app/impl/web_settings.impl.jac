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

impl read_settings -> SettingsPage {
    return SettingsPage(specs=setting_specs(), values=profile_values(profile_of(root)));
}

impl save_settings(values: dict[str, str]) -> str {
    return apply_settings(profile_of(root), values);
}

impl import_from_page(file: File | None, map_private_flag: bool) -> list[str] {
    if file is None {
        return ["Please select a file to import."];
    }
    try {
        text = file.read().decode("utf-8");
    } except UnicodeDecodeError {
        return ["An error occurred during bookmark import."];
    }
    result = import_netscape(root, text, map_private_flag);
    said = [str(result.success) + " bookmarks were successfully imported."];
    if result.failed > 0 {
        said.append(
            str(result.failed)
                + " bookmarks could not be imported. Please check the logs for more details.",
        );
    }
    return said;
}

impl export_for_page -> ExportedFile {
    text = export_netscape(list_bookmarks(root));
    stamp = now_utc().strftime("bookmarks_%Y-%m-%d_%H-%M-%S.html");
    return ExportedFile(file=File(text.encode("utf-8"), "text/plain"), name=stamp);
}
