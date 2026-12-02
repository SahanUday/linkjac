import from "@jac/runtime" { sign_in }
def:pub SettingsForm -> JsxElement;
def:pub SettingField(
    spec: SettingSpec, value: str, off: bool, hidden: bool, on_change: Callable[[str, str], None]
) -> JsxElement;
