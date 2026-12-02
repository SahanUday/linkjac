impl Gateway.relay(method: str) {
    length = body_length(self.headers.get("Content-Length") or "");
    body = self.rfile.read(length) if length > 0 else b"";
    headers: dict[str, str] = {};
    for (name, value) in self.headers.items() {
        headers[name.lower()] = value;
    }
    parts = self.path.split("?", 1);
    sent = Request(
        method=method,
        path=parts[0],
        query=parts[1] if len(parts) > 1 else "",
        headers=marked_headers(headers, False),
        body=body,
        client=self.client_address[0],
    );
    if sent.path.startswith(prefix_now) or is_static(sent.path) {
        fault = header_fault(sent.headers.get("authorization", ""));
        reply = detail_reply(401, fault)
            if fault and not is_static(sent.path)
            else rest_reply_from(answer(rest_call_for(sent)));
    } else {
        reply = answer(sent);
    }
    self.send_response(reply.status);
    if reply.body or reply.pieces is not None {
        self.send_header("Content-Type", reply.ctype);
    }
    for (name, value) in reply.headers.items() {
        self.send_header(name, value);
    }
    length = len(reply.body) if reply.pieces is None else reply.length;
    self.send_header("Content-Length", str(length));
    self.end_headers();
    if method == "HEAD" {
        return;
    }
    if reply.pieces is None {
        self.wfile.write(reply.body);
        return;
    }
    for piece in reply.pieces {
        self.wfile.write(piece);
    }
}

impl Gateway.do_GET {
    self.relay("GET");
}

impl Gateway.do_POST {
    self.relay("POST");
}

impl Gateway.do_PUT {
    self.relay("PUT");
}

impl Gateway.do_PATCH {
    self.relay("PATCH");
}

impl Gateway.do_DELETE {
    self.relay("DELETE");
}

impl Gateway.do_HEAD {
    self.relay("HEAD");
}

impl Gateway.log_message(format: str, *args: any) {}

impl answer(sent: Request) -> Response {
    handle = handler_now;
    return handle(sent);
}

def is_static(path: str) -> bool {
    return bool(static_now) and path.startswith(static_now);
}

impl header_fault(header: str) -> str {
    words = token_words(header);
    if not words or len(words) == 2 {
        return "";
    }
    if len(words) == 1 {
        return "Invalid token header. No credentials provided.";
    }
    return "Invalid token header. Token string should not contain spaces.";
}

impl body_length(header: str) -> int {
    try {
        return max(int(header), 0);
    } except (ValueError, OverflowError) {
        return 0;
    }
}

impl body_text(body: bytes) -> str | None {
    try {
        return body.decode("utf-8");
    } except ValueError {
        return None;
    }
}

impl rest_call_for(sent: Request) -> Request {
    arguments = {
        "method": sent.method,
        "path": sent.path,
        "query": sent.query,
        "origin": "http://" + sent.headers.get("host", ""),
    };
    arguments["body"] = body_text(sent.body);
    carries_token = bool(token_words(sent.headers.get("authorization", "")));
    to_api = not is_static(sent.path);
    return Request(
        method="POST",
        path=call_now if carries_token and to_api else public_call_now,
        query="",
        headers=marked_headers(sent.headers, to_api),
        body=json.dumps({"args": arguments}).encode("utf-8"),
        client=sent.client,
    );
}

def detail_reply(status: int, detail: str) -> Response {
    return Response(
        status=status,
        ctype="application/json",
        body=refusal_body(detail).encode("utf-8"),
        headers={},
        events=None,
    );
}

def file_reply(kept: dict[str, str]) -> Response {
    inner = answer(
        Request(
            method="GET",
            path="/__jac/files/" + kept["file"],
            query="",
            headers={},
            body=b"",
            client="127.0.0.1",
        ),
    );
    if inner.status != 200 or kept["name"] == "" {
        return inner;
    }
    inner.headers["Content-Disposition"] = f'attachment; filename="{kept["name"]}"';
    return inner;
}

impl rest_reply_from(inner: Response) -> Response {
    if inner.status == 401 {
        return detail_reply(401, "Invalid token.");
    }
    try {
        decoded = json.loads(inner.body.decode("utf-8"));
        if inner.status == 200 and decoded["ok"] {
            data = decoded["data"];
            if data["status"] == 200 and data["body"].startswith('{"__file__"') {
                return file_reply(json.loads(data["body"])["__file__"]);
            }
            return Response(
                status=data["status"],
                ctype="application/json",
                body=data["body"].encode("utf-8"),
                headers={},
                events=None,
            );
        }
        return detail_reply(inner.status, decoded.get("detail", ""));
    } except (ValueError, KeyError, TypeError, AttributeError) {
        return detail_reply(500, "The app answered in a form the REST bridge does not know.");
    }
}

impl RestBridge.open(host: dyn Host) {}

impl RestBridge.send(address: str, r: Request, seconds: float) -> Response {
    where = urlsplit(address);
    link = HTTPConnection(where.hostname, where.port, timeout=seconds);
    try {
        link.request(
            r.method, r.path + ("?" + r.query if r.query else ""), body=r.body, headers=r.headers
        );
        got = link.getresponse();
        return Response(
            status=got.status,
            ctype=got.getheader("Content-Type") or "",
            body=got.read(),
            headers={name.lower(): value for (name, value) in got.getheaders()},
            events=None,
        );
    } finally {
        link.close();
    }
}

impl RestBridge.claim(address: str) -> Claim {
    parts = address.rsplit(":", 1);
    try {
        server = ThreadingHTTPServer((parts[0], int(parts[1])), Gateway);
    } except OSError as e {
        raise CannotListen(reason=str(e));
    }
    return Door(server=server);
}

impl RestBridge.listen(
    claim: Claim,
    handle: Callable[[Request], Response],
    ticks: list[Tick],
    listening: Callable[[int], None] | None,
) {
    prefix_now = self.api_prefix;
    call_now = self.call_path;
    public_call_now = self.public_call_path;
    static_now = self.static_prefix;
    handler_now = handle;
    door = claim as Door;
    if listening is not None {
        listening(door.server.server_port);
    }
    print(
        f"listening on http://{door.server.server_address[0]}:{door.server.server_port}/",
        flush=True,
    );
    door.server.serve_forever();
}

impl RestBridge.on_loop(work: Callable[[], None]) {
    work();
}

impl RestBridge.serving -> bool {
    return True;
}

impl RestBridge.serves_paths -> bool {
    return True;
}
