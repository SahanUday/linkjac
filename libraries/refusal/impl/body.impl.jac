import json;

impl refusal_body(detail: str) -> str {
    return json.dumps({"detail": detail});
}
