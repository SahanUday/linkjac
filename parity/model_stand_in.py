"""A stand-in for the model provider's Messages API, for the checks of tag suggestions: it keeps what it is sent and answers as a check last told it to.

POST /__answer {"tags": [...]} or {"text": "..."} or {"status": 500}, each with an optional "delay" in seconds; GET /__seen; POST /v1/messages is the API.
"""

import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

lock = threading.Lock()
answer = {"tags": []}
seen = []


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, value):
        data = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path != "/__seen":
            return self.reply(404, {})
        with lock:
            self.reply(200, seen)

    def do_POST(self):
        global answer
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        if self.path == "/__answer":
            with lock:
                answer = body
                seen.clear()
            return self.reply(200, {})
        if self.path != "/v1/messages":
            return self.reply(404, {})
        with lock:
            now = dict(answer)
            seen.append({"headers": {name.lower(): value for name, value in self.headers.items()}, "body": body})
        time.sleep(now.get("delay", 0))
        if "status" in now:
            return self.reply(now["status"], {"type": "error", "error": {"type": "api_error", "message": "the stand-in refuses"}})
        text = now.get("text", json.dumps({"result": now.get("tags", [])}))
        # A thinking block comes first, as the models that always think send one.
        content = [{"type": "thinking", "thinking": "", "signature": "stand-in"}, {"type": "text", "text": text}]
        self.reply(200, {"id": "msg_stand_in", "type": "message", "role": "assistant", "model": body.get("model", ""), "content": content,
                         "stop_reason": "end_turn", "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}})


ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
