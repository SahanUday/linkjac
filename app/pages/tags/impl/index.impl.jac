impl page(*rest: str) -> JsxPage {
    if len(rest) == 1 and rest[0] == "new" {
        return <TagDialog />;
    }
    if len(rest) == 2 and rest[1] == "edit" {
        return <TagDialog tag_id={int(rest[0])} />;
    }
    return <TagTable />;
}
