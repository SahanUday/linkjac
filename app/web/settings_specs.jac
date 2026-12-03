obj SettingSpec {
    has name: str,
        label: str,
        kind: str,
        caption: str = "",
        help: str = "",
        options: list[list[str]] = [];
}

def setting_specs -> list[SettingSpec];
