import json;

impl reply_json(status: int, value: any) -> ApiReply {
    return ApiReply(status=status, body=json.dumps(value));
}

impl reply_detail(status: int, detail: str) -> ApiReply {
    return ApiReply(status=status, body=refusal_body(detail));
}

impl reply_not_found -> ApiReply {
    return reply_detail(404, not_found);
}

impl reply_field_errors(errors: dict[str, list[str]]) -> ApiReply {
    return reply_json(400, errors);
}

impl reply_not_allowed(method: str) -> ApiReply {
    return reply_detail(405, f"Method \"{method}\" not allowed.");
}

impl reply_bad_body(body: str | None) -> ApiReply {
    if body is None {
        return reply_detail(400, "JSON parse error - the body is not UTF-8 text");
    }
    try {
        json.loads(body);
    } except ValueError as fault {
        return reply_detail(400, f"JSON parse error - {fault}");
    }
    return reply_field_errors({"non_field_errors": ["Invalid data. Expected a dictionary."]});
}

impl reply_file(content_type: str, file_id: str, filename: str) -> ApiReply {
    return reply_json(200, {"__file__": {"type": content_type, "file": file_id, "name": filename}});
}

impl reply_empty(status: int) -> ApiReply {
    return ApiReply(status=status);
}
