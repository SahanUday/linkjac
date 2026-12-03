impl profile_values(profile: UserProfile) -> dict[str, str] {
    values: dict[str, str] = {};
    for spec in setting_specs() {
        kept = getattr(profile, spec.name);
        if spec.kind == "check" {
            values[spec.name] = "on" if kept else "";
        } else {
            values[spec.name] = str(kept);
        }
    }
    return values;
}

impl apply_settings(profile: UserProfile, values: dict[str, str]) -> str {
    checked: dict[str, any] = {};
    for spec in setting_specs() {
        given = values.get(spec.name, "");
        if spec.kind == "check" {
            checked[spec.name] = given == "on";
        } elif spec.kind == "select" {
            if given not in [option[0] for option in spec.options] {
                return spec.label + " is not one of its choices.";
            }
            checked[spec.name] = given;
        } elif spec.kind == "number" {
            if not given.strip().lstrip("-").isdigit() {
                return spec.label + " must be a whole number.";
            }
            checked[spec.name] = int(given);
        } else {
            checked[spec.name] = given;
        }
    }
    if checked["items_per_page"] < 10 {
        return "Items per page must be at least 10.";
    }
    for (name, kept) in checked.items() {
        if name != "custom_css" {
            setattr(profile, name, kept);
        }
    }
    set_custom_css(profile, checked["custom_css"]);
    return "";
}
