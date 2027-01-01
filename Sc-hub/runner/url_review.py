"""Single-use, ordered HTML and feed review permits from the trusted relay only."""
import json
import re
import threading
import time
from urllib.parse import urlsplit
from uuid import UUID

from feeds import feed_section
from extraction import local_path, article_in_scope, document


class ReviewGate:
    def __init__(self, policy, fetch, clock=time.monotonic):
        self.policy, self.fetch, self.clock = policy, fetch, clock
        self.lock = threading.Lock()
        self.pending = self.session = None
        self.after = 0

    def grant(self, permit):
        ticket, step = permit["ticket"], permit["step"]
        section, target = permit["section"], permit["article"]
        listing, delay = section["path"], permit["delay"]
        feed = permit.get("feed") is True
        if feed:
            if target is not None or not feed_section([section]) or step == 2:
                raise ValueError("Invalid feed review")
            target = listing
        source = urlsplit(permit["url"])
        host = source.hostname or ""
        if (str(UUID(ticket)) != ticket or type(step) is not int or step not in (0, 1, 2)
                or type(delay) is not int or not 1 <= delay <= 45
                or source.scheme != "https" or source.netloc != host or source.query or source.fragment
                or not re.fullmatch(r"(?:[a-z0-9][a-z0-9-]{0,62}\.)+[a-z]{2,63}", host)
                or host.endswith((".local", ".internal", ".localhost", ".onion", ".test", ".invalid",
                                  ".gov.ma", ".europa.eu", ".arpa", ".lan", ".home"))
                or host in ("check.torproject.org", "gov.ma", "europa.eu")
                or (not feed and section.get("format", "html") != "html") or section.get("excerpt") or section.get("next_page")
                or listing == "/robots.txt" or not listing.startswith("/") or local_path(listing, "/", None) != listing
                or (not feed and not article_in_scope(section, target)) or target == "/robots.txt"
                or not listing.isascii() or not target.isascii()):
            raise ValueError("Invalid review")
        with self.lock:
            proof = permit["proof"]
            if not proof or not self.policy.ready() or self.policy.nonce != proof or self.clock() < self.after:
                raise ValueError("Unavailable")
            identity = (ticket, host, listing, target, delay, proof, feed)
            if step and self.session != (identity, step):
                raise ValueError("Out of order")
            self.pending = (identity, step, self.clock() + 8)
            self.session = None

    def read(self, request):
        with self.lock:
            if not self.pending:
                return None
            identity, step, deadline = self.pending
            ticket, host, listing, target, delay, proof, feed = identity
            if request != {"ticket":ticket, "step":step}:
                return None
            self.pending = None
            if self.clock() >= deadline or not self.policy.ready() or proof != self.policy.nonce:
                return None
            try:
                path = ("/robots.txt", listing, target)[step]
                body = self.fetch(host, path, review="robots" if step == 0 else ("feed" if feed else "html"))
                text = body.decode("utf-8-sig")
                if not self.policy.ready() or proof != self.policy.nonce:
                    raise ValueError("policy")
                origin = "https://" + host
                if step == 0:
                    check_rules(text, origin, listing, target, delay)
                elif feed:
                    return json.dumps({"body":text},ensure_ascii=False).encode()
                elif step == 1:
                    root = document(text)
                    if root.xpath("//base[@href]") or not any(
                            local_path(a.get("href"), listing, origin) == target
                            for a in root.xpath("//a[@href]")):
                        raise ValueError("links")
                if step < 2:
                    self.session = (identity, step+1)
                return json.dumps({"body":text if step else ""}, ensure_ascii=False).encode()
            except Exception as exc:
                reason = str(exc)
                self.policy.deadline = 0
                return json.dumps({"error":reason if reason in ("links","policy","refused","robots")
                                   else "robots" if not step else "response"}).encode()
            finally:
                self.after = self.clock() + delay


def check_rules(text, origin, listing, target, delay):
    from protego import Protego
    ua = "SC-Hub/2.0"
    if not re.search(r"(?im)^\s*user-agent\s*:\s*[^\s#]", text) or "<" in text:
        raise ValueError("robots")
    rules = Protego.parse(text)
    if (not all(rules.can_fetch(origin+p, ua) for p in (listing, target))
            or (rules.crawl_delay(ua) or 0) > delay or rules.request_rate(ua)
            or rules.visit_time(ua)):
        raise ValueError("robots")
