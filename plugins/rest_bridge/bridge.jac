import json;
import base64;
import threading;
import from http.client { HTTPConnection }
import from urllib.parse { urlsplit }
import from http.server { BaseHTTPRequestHandler, ThreadingHTTPServer }
import from common.contract { Host }
import from token_header.words { token_words }
import from token_header.api_mark { marked_headers }
import from refusal.body { not_found, refusal_body }
import from transport.contract { Transport, Request, Response, Tick, Claim, CannotListen }

glob prefix_now: str = "",
     call_now: str = "",
     public_call_now: str = "",
     static_now: str = "",
     handler_now: Callable[[Request], Response] | None = None;

obj Door(Claim) {
    has server: ThreadingHTTPServer;
}

class Gateway(BaseHTTPRequestHandler) {
    def relay(method: str);

    def do_GET;

    def do_POST;

    def do_PUT;

    def do_PATCH;

    def do_DELETE;

    override def log_message(format: str, *args: any);
}

def takes_nothing(sent: Request, api_prefix: str) -> bool;
def answer(sent: Request) -> Response;
def header_fault(header: str) -> str;
def body_length(header: str) -> int;
def body_text(body: bytes) -> str | None;
def rest_call_for(sent: Request) -> Request;
def rest_reply_from(inner: Response) -> Response;

obj RestBridge(Transport) {
    has api_prefix: str = "/api/",
        call_path: str = "",
        public_call_path: str = "",
        static_prefix: str = "";

    def open(host: dyn Host);

    def send(address: str, r: Request, seconds: float) -> Response;

    def claim(address: str) -> Claim;

    def listen(
        claim: Claim,
        handle: Callable[[Request], Response],
        ticks: list[Tick],
        listening: Callable[[int], None] | None,
    );

    def on_loop(work: Callable[[], None]);

    def serving -> bool;

    def serves_paths -> bool;
}
