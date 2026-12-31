import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

try:
    from pip_engine import PipSession
except ImportError:
    class PipSession:
        def reply(self, message):
            if not message.strip():
                return ["Please enter a message."]
            return [f"Pip received: {message}"]

pip = PipSession()
HTML_FILE = Path(__file__).with_name("index.html")


class PipHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_FILE.read_bytes())

    def do_POST(self):
        if self.path != "/chat":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length).decode("utf-8"))
        replies = pip.reply(payload.get("message", ""))
        body = json.dumps({"replies": replies}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("Open http://127.0.0.1:8000 in your browser")
    HTTPServer(("127.0.0.1", 8000), PipHandler).serve_forever()
