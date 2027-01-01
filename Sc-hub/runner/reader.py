"""Local catalogue transport. Only an explicitly granted, finite set of pages is readable."""
from dataclasses import dataclass, field
import json
import os
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID

from extraction import local_path
from private_link import Quiet, Server

MAX_BYTES = 512 * 1024


def unique_fields(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate key")
    return obj


@dataclass
class Grant:
    origin: str
    paths: frozenset
    remaining: int
    delay: int
    expires: float
    used: set = field(default_factory=set)


class Registry:
    """One short-lived grant per job. No URLs, headers or files from the caller."""

    def __init__(self, provider, clock=time.monotonic):
        self.provider = provider
        self.clock = clock
        self.jobs = {}
        self.next_at = {}
        self.lock = threading.Lock()
        self.busy = set()

    def register(self, job, paths, ttl=45):
        token = job["token"]
        scope = job["scope"]
        origin = urlsplit(scope["url"])
        if (str(UUID(token)) != token or job.get("version") != 2
                or origin.scheme != "https" or origin.username is not None
                or not origin.hostname or origin.port not in (None, 443)
                or origin.query or origin.fragment or not 0 < ttl <= 45
                or type(scope["pages"]) is not int or not 1 <= scope["pages"] <= 10
                or type(scope["delay"]) is not int or not 1 <= scope["delay"] <= 86400):
            raise ValueError("Invalid grant")
        roots = [s["path"] for s in scope["sections"]]
        allowed = frozenset(paths)
        if not 1 <= len(allowed) <= 256:
            raise ValueError("Invalid manifest")
        for path in [*roots, *allowed]:
            if (not path.startswith("/") or local_path(path, "/", None) != path
                    or not any(path == root or path.startswith(root.rstrip("/") + "/") for root in roots)):
                raise ValueError("Invalid manifest path")
        with self.lock:
            now = self.clock()
            self.jobs = {k: g for k, g in self.jobs.items() if g.expires > now}
            self.next_at = {k: t for k, t in self.next_at.items() if t > now}
            if token in self.jobs:
                raise ValueError("Duplicate grant")
            self.jobs[token] = Grant(origin.hostname, allowed, scope["pages"], scope["delay"], now + ttl)

    def revoke(self, token):
        with self.lock:
            self.jobs.pop(token, None)

    def renew(self, token):
        # Called only by the trusted controller after accepted heartbeat.
        with self.lock:
            now = self.clock()
            grant = self.jobs.get(token)
            if not grant or grant.expires <= now:
                raise ValueError("Expired grant")
            grant.expires = now + 45

    def read(self, token, path):
        if not isinstance(token, str) or not isinstance(path, str):
            return None
        with self.lock:
            grant = self.jobs.get(token)
            now = self.clock()
            if (not grant or grant.expires <= now or grant.remaining <= 0
                    or path not in grant.paths or path in grant.used
                    or grant.origin in self.busy or now < self.next_at.get(grant.origin, 0)):
                return None
            self.busy.add(grant.origin)
            grant.remaining -= 1
            grant.used.add(path)
        try:
            body = self.provider(grant.origin, path)
            if not isinstance(body, bytes) or not 0 < len(body) <= MAX_BYTES:
                raise ValueError("Rejected page")
            body.decode("utf-8", errors="strict")
        except Exception:
            self.revoke(token)
            return None
        finally:
            with self.lock:
                self.busy.discard(grant.origin)
                self.next_at[grant.origin] = self.clock() + grant.delay
        with self.lock:
            if self.jobs.get(token) is grant and self.clock() < grant.expires:
                return body
        return None


class Reader(Quiet):
    def forward(self, method, path, body):
        if method != "POST" or path != "/page" or len(body) > 4096:
            return None
        if self.headers.get("Authorization") or self.headers.get("Cookie"):
            return None
        request = json.loads(body, object_pairs_hook=unique_fields)
        if not isinstance(request, dict) or set(request) != {"path", "token"}:
            return None
        return self.server.registry.read(request["token"], request["path"])


def server(path, registry):
    # Refuse to replace an existing socket, including the production reader.
    sock = Server(os.fspath(path), Reader)
    sock.registry = registry
    Path(path).chmod(0o600)
    return sock
