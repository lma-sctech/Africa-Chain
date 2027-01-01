"""Only two local services and a fixed diagnostic. No URL from a job is accepted."""
import http.client
import http.server
import ipaddress
import json
import os
from pathlib import Path
import socket
import socketserver
import ssl
import sys
import threading
import time

LINK = "/links/local.sock"
CHECK = "/checks/test.sock"
RUNNER = "/api/v1/runner/"
MODEL = "qwen3.5:4b"
MAX = 256 * 1024
ALLOWED = {RUNNER + op for op in ("claim", "finish", "heartbeat", "batch")}


class UnixHTTP(http.client.HTTPConnection):
    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self.host)


def local(path, data=None, token=None, timeout=6, channel=LINK):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    conn = UnixHTTP(channel, timeout=timeout)
    try:
        conn.request("GET" if data is None else "POST", path, data, headers)
        response = conn.getresponse()
        if response.status != 200:
            raise OSError("local service refused")
        return response.read(2 * 1024 * 1024)
    finally:
        conn.close()


def isolated():
    # Check the active namespace rather than trusting the deployment flag.
    interfaces = {name for _, name in socket.if_nameindex()}
    return interfaces == {"lo"} and len(Path("/proc/net/route").read_text().splitlines()) == 1


def probe():
    # No caller-supplied destinations, credentials, redirects or direct fallback.
    conn = http.client.HTTPSConnection("tor-gateway", 8118, timeout=12,
                                      context=ssl.create_default_context())
    try:
        conn.set_tunnel("check.torproject.org", 443)
        conn.request("GET", "/api/ip", headers={"User-Agent": "SC-Hub-Diagnostic/1.0"})
        result = conn.getresponse()
        if result.status != 200:
            return False
        obj = json.loads(result.read(4096))
        return obj.get("IsTor") is True and ipaddress.ip_address(obj["IP"]).is_global
    finally:
        conn.close()


class Quiet(http.server.BaseHTTPRequestHandler):
    timeout = 15

    def log_message(self, *args):
        pass

    def reply(self, code, data=b""):
        self.send_response_only(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.dispatch()

    def do_POST(self):
        self.dispatch()

    def dispatch(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 <= size <= MAX or self.headers.get("Transfer-Encoding"):
                return self.reply(400)
            body = self.rfile.read(size)
            result = self.forward(self.command, self.path, body)
            if result is None:
                return self.reply(403)
            return self.reply(200, result)
        except Exception:
            self.reply(502)


class Local(Quiet):
    def forward(self, method, path, body):
        headers = {"Content-Type": "application/json"}
        port, timeout = 11434, 600
        if method == "POST" and path in ALLOWED:
            port, timeout = 18725, 6
            headers["Authorization"] = self.headers["Authorization"]
        elif method == "POST" and path == "/api/chat":
            obj = json.loads(body)
            if obj.get("model") != MODEL or obj.get("stream") is not False:
                return None
        elif method != "GET" or path not in ("/api/tags", "/api/ps") or body:
            return None
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
        try:
            conn.request(method, path, body, headers)
            res = conn.getresponse()
            if res.status != 200:
                raise OSError("upstream rejected")
            return res.read(2 * 1024 * 1024)
        finally:
            conn.close()


class Diagnostic(Quiet):
    def forward(self, method, path, body):
        if (method, path, body) != ("GET", "/check", b""):
            return None
        with self.server.guard:
            if time.monotonic() < self.server.next_check:
                return None
            self.server.next_check = time.monotonic() + 30
        return json.dumps({"ok": probe()}).encode()


class Server(socketserver.ThreadingUnixStreamServer):
    daemon_threads = True
    def handle_error(self, *args):
        pass


if __name__ == "__main__":
    path, handler = {"local": (LINK, Local), "diagnostic": (CHECK, Diagnostic)}[sys.argv[1]]
    os.umask(0o077)
    Path(path).unlink(missing_ok=True)
    with Server(path, handler) as server:
        server.guard = threading.Lock()
        server.next_check = 0
        server.serve_forever()
