obj ApiCall {
    has method: str,
        segments: list[str],
        query: dict[str, str],
        body: str | None,
        origin: str;
}

def make_call(method: str, path: str, query: str, body: str | None, origin: str) -> ApiCall;
def query_value(call: ApiCall, name: str, fallback: str = "") -> str;
def id_in_path(text: str) -> int;
def body_object(call: ApiCall) -> dict[str, any] | None;
