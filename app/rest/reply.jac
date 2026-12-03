import from refusal.body { not_found, refusal_body }

obj ApiReply {
    has status: int,
        body: str = "";
}

def reply_json(status: int, value: any) -> ApiReply;
def reply_not_found -> ApiReply;
def reply_detail(status: int, detail: str) -> ApiReply;
def reply_field_errors(errors: dict[str, list[str]]) -> ApiReply;
def reply_not_allowed(method: str) -> ApiReply;
def reply_bad_body(body: str | None) -> ApiReply;
def reply_file(content_type: str, file_id: str, filename: str) -> ApiReply;
def reply_empty(status: int) -> ApiReply;
