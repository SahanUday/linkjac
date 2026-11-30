glob mark_name: str = "x-linkjac-api";

impl marked_headers(headers: dict[str, str], to_api: bool) -> dict[str, str] {
    kept = {name: value for (name, value) in headers.items() if name.lower() != mark_name};
    if to_api {
        kept[mark_name] = "yes";
    }
    return kept;
}

impl marked_for_api(headers: dict[str, str]) -> bool {
    return headers.get(mark_name, "") == "yes";
}
