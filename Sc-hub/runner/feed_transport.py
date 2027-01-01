"""Dedicated feed reader. Three roles with disjoint socket mounts."""
import http.client
import ipaddress
import json
import os
from pathlib import Path
import re
import select
import socket
import socketserver
import ssl
import sys
import threading
import time
import uuid
from urllib.parse import urlsplit

from feeds import feed_section
from url_review import ReviewGate
from private_link import LINK, RUNNER, Local, Quiet, Server, isolated, local
from reader import MAX_BYTES, Reader, Registry, unique_fields

BUS = "/catalogue/reader.sock"
CONTROL = "/control/grant.sock"
PROXY = "/gateway/connect.sock"
CHECK_HOST = "check.torproject.org"


class Pipe(socketserver.BaseRequestHandler):
    """Only this role has a network. Its sole destination is the pinned gateway."""
    def handle(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as upstream:
            upstream.settimeout(10)
            upstream.connect((self.server.address, 8118))
            self.request.settimeout(10)
            end = time.monotonic() + 20
            while time.monotonic() < end:
                ready, _, _ = select.select([self.request, upstream], [], [], 10)
                if not ready:
                    return
                for stream in ready:
                    block = stream.recv(16384)
                    if not block:
                        return
                    (self.request if stream is upstream else upstream).sendall(block)


class Tunnel(http.client.HTTPConnection):
    def connect(self):
        if not isolated():
            raise OSError("Reader is not isolated")
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(PROXY)
        self._tunnel()
        self.sock = ssl.create_default_context().wrap_socket(self.sock, server_hostname=self._tunnel_host)


def fetch(host, path, diagnostic=False, *, review=None):
    conn = Tunnel("gateway", timeout=12)
    try:
        conn.set_tunnel(host, 443)
        conn.request("GET", path, headers={"User-Agent": "SC-Hub/2.0", "Connection": "close"})
        response = conn.getresponse()
        limit = 4096 if diagnostic else MAX_BYTES
        mime = response.headers.get_content_type()
        if review and response.status != 200:
            raise ValueError("refused")
        if review == "feed" and response.headers.get_content_charset("utf-8") not in ("utf-8","utf8"):
            raise ValueError("response")
        if review in ("robots","html"):
            if (mime != ("text/plain" if review == "robots" else "text/html")
                    or response.headers.get_content_charset("utf-8") not in ("utf-8", "utf8")):
                raise ValueError("response")
        if (response.status != 200 or response.headers.get("Content-Encoding", "identity") != "identity"
                or (review in (None,"feed") and not diagnostic and mime not in {
                    "application/rss+xml", "application/atom+xml", "application/xml", "text/xml"})
                or (response.length is not None and response.length > limit)):
            raise ValueError("Refused response")
        length = response.length
        body = response.read(limit + 1)
        if not body or len(body) > limit or (length is not None and length != len(body)):
            raise ValueError("Rejected body")
        return body
    finally:
        conn.close()


def manifest(job):
    scope = job["scope"]
    section = feed_section(scope["sections"])
    url = urlsplit(scope["url"])
    if (not section or scope["excerpt"] is not False or scope["kind"] not in ("press", "news")
            or not url.hostname or url.netloc != url.hostname
            or not re.fullmatch(r"(?:[a-z0-9][a-z0-9-]{0,62}\.)+[a-z]{2,63}", url.hostname)
            or url.hostname.endswith((".local", ".internal", ".onion", ".localhost", ".invalid", ".test"))
            or url.hostname == CHECK_HOST):
        raise ValueError("Only public HTTPS feeds are supported")
    return [section["path"]]


class Policy:
    def __init__(self):
        self.instance = str(uuid.uuid4())
        self.guard = threading.Lock()
        self.next_check = self.deadline = 0
        self.nonce = None
        self.registry = Registry(self.download)
        self.review = ReviewGate(self, fetch)

    def ready(self):
        return time.monotonic() < self.deadline and isolated() and Path(PROXY).is_socket()

    def download(self, host, path):
        if not self.ready():
            raise OSError("Missing probe")
        try:
            return fetch(host, path)
        except Exception:
            self.deadline = 0
            raise

    def check(self, nonce):
        if str(uuid.UUID(nonce)) != nonce:
            raise ValueError
        with self.guard:
            now = time.monotonic()
            self.deadline = 0
            self.nonce = None
            if now < self.next_check:
                return False
            self.next_check = now + 30
            result = json.loads(fetch(CHECK_HOST, "/api/ip", diagnostic=True))
            if result.get("IsTor") is not True or not ipaddress.ip_address(result["IP"]).is_global:
                return False
            self.deadline = now + 300
            self.nonce = nonce
            return self.ready()


class Public(Reader):
    def forward(self, method, path, body):
        if (method, path, body) == ("GET", "/health", b""):
            if isolated() and Path(PROXY).is_socket():
                return json.dumps({"instance": self.server.policy.instance,"url_review":True,"feed_url":True}).encode()
            return None
        if method == "POST" and path == "/review" and len(body) <= 256:
            return self.server.policy.review.read(json.loads(body, object_pairs_hook=unique_fields))
        if method == "POST" and path == "/verify":
            return json.dumps({"ok": self.server.policy.check(json.loads(body)["nonce"])}).encode()
        return super().forward(method, path, body)


class Control(Quiet):
    """Only the trusted API relay can register, renew or revoke a job."""
    def forward(self, method, path, body):
        policy = self.server.policy
        if method != "POST" or not isolated():
            return None
        payload = json.loads(body, object_pairs_hook=unique_fields)
        if path == "/status":
            return json.dumps(dict(instance=policy.instance, nonce=policy.nonce if policy.ready() else None)).encode()
        if path == "/close":
            policy.registry.revoke(payload["token"])
        elif path == "/review" and policy.ready():
            policy.review.grant(payload)
        elif path == "/open" and policy.ready():
            policy.registry.register(payload, manifest(payload))
        elif path == "/renew" and policy.ready():
            policy.registry.renew(payload["token"])
        else:
            return None
        return b"{}"


def control(path, payload):
    return json.loads(local(path, json.dumps(payload).encode(), timeout=3, channel=CONTROL))


class Relay(Local):
    def forward(self, method, path, body):
        if not path.startswith(RUNNER) or method != "POST":
            return super().forward(method, path, body)
        action = path[len(RUNNER):]
        request = json.loads(body, object_pairs_hook=unique_fields)
        for key in ("reader_id", "reader_verified"):
            request.pop(key, None)
        if action in ("claim", "heartbeat"):
            try:
                status = control("/status", {})
                if request.get("reader_instance") == status["instance"]:
                    request["reader_id"] = status["instance"]
                    request["reader_verified"] = status["nonce"]
            except (OSError, ValueError, KeyError):
                pass
        response = super().forward(method, path, json.dumps(request).encode())
        if not response:
            return response
        reply = json.loads(response)
        if action == "claim" and "url_permit" in reply:
            control("/review", reply["url_permit"])
            return b'{"permitted":true}'
        if action == "claim" and "scope" in reply and not reply.get("delivered"):
            control("/open", reply)
        elif action == "finish" or reply.get("stop"):
            control("/close", {"token": request["token"]})
        elif action == "heartbeat" and reply.get("accepted"):
            control("/renew", {"token": request["token"]})
        return response


def bind(path, handler):
    Path(path).unlink(missing_ok=True)
    return Server(path, handler)


def main(role):
    os.umask(0o077)
    if role == "pipe":
        address = ipaddress.IPv4Address(os.environ["GATEWAY_IP"])
        if not address.is_private or address.is_loopback or address.is_link_local:
            raise ValueError("Invalid gateway")
        with bind(PROXY, Pipe) as server:
            server.address = str(address)
            server.serve_forever()
    elif role == "reader" and isolated():
        with bind(CONTROL, Control) as controller, bind(BUS, Public) as reader:
            reader.policy = controller.policy = Policy()
            reader.registry = reader.policy.registry
            threading.Thread(target=controller.serve_forever, daemon=True).start()
            reader.serve_forever()
    elif role == "relay":
        with bind(LINK, Relay) as relay:
            relay.serve_forever()
    else:
        raise ValueError("Invalid role or isolation")


if __name__ == "__main__":
    main(sys.argv[1])
