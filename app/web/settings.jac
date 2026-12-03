obj SettingsPage {
    has specs: list[SettingSpec] = [],
        values: dict[str, str] = {};
}

def:prot change_profile(
    enable_favicons: bool, enable_automatic_html_snapshots: bool, enable_sharing: bool = False
) -> bool;
def:prot save_search_preferences(sort: str, shared: str, unread: str) -> bool;
def:prot read_settings -> SettingsPage;
def:prot save_settings(values: dict[str, str]) -> str;

obj ExportedFile {
    has file: File | None = None,
        name: str = "";
}

@accepts(most=67108864)
def:prot import_from_page(file: File | None, map_private_flag: bool) -> list[str];
def:prot export_for_page -> ExportedFile;
