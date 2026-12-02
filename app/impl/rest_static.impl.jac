impl static_route(method: str, path: str) -> ApiReply {
    if method != "GET" {
        return reply_not_allowed(method);
    }
    found = find_favicon(path.removeprefix(favicon_path));
    if found is None {
        return reply_not_found();
    }
    return reply_file(found.content_type, found.image.id, "");
}
