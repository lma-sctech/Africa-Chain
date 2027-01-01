"""Offline socket recipe, optionally ranking the fixtures with the local model."""
import http.client
import http.server
import json
import os
import sys
import tempfile
import threading
import unittest
from uuid import uuid4

import agent_v2 as agent
from catalogue import collect, choose_plan
from private_link import isolated, local
from reader import Registry, server, MAX_BYTES

REAL_MODEL = "--qwen" in sys.argv
if REAL_MODEL:
    sys.argv.remove("--qwen")


def make_job(idx=0):
    return dict(version=2, token=str(uuid4()), discover=True, delivered=False,
                scope=dict(url=f"https://source-{idx}.invalid/", languages=["fr", "ar"],
                           pages=3, delay=1, kind="news", excerpt=False,
                           sections=[dict(path="/news/", links="article a", title="h1", date="time")]))


def samples():
    pages = {"/news/": b'<article><a href="fr">1</a><a href="ar">2</a><a href="fr">1</a></article>'}
    for lang, title in (("fr","Transport local"),("ar","النقل المحلي")):
        pages["/news/"+lang] = (
            f'<html lang="{lang}"><h1>{title}</h1><time>2026-12-30</time></html>'
        ).encode()
    return pages


class Site(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        self.server.requests.append(self.path)
        if self.headers.get("Cookie") or self.headers.get("Authorization"):
            self.send_error(403)
            return
        if self.path == "/news/redirect":
            self.send_response(302)
            self.send_header("Location", "/news/fr")
            self.end_headers()
            return
        body = samples().get(self.path)
        if not body:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type","text/html")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class Transport(unittest.TestCase):
    def setUp(self):
        self.assertTrue(isolated())
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        original = agent.READER
        agent.READER = os.path.join(self.tmp.name,"reader.sock")
        self.addCleanup(setattr, agent, "READER", original)
        self.origin = http.server.HTTPServer(("127.0.0.1", 0), Site)
        self.origin.requests = []
        self.start(self.origin)
        self.registry = Registry(self.fetch)
        self.start(server(agent.READER, self.registry))
        self.assertTrue(agent.available())

    def start(self, srv):
        thread = threading.Thread(target=srv.serve_forever, args=(0.05,), daemon=True)
        thread.start()
        self.addCleanup(srv.server_close)
        self.addCleanup(thread.join, 2)
        self.addCleanup(srv.shutdown)

    def fetch(self, host, path):
        # Test-only origin, fixed loopback address, no redirect handling.
        if host not in {f"source-{i}.invalid" for i in range(3)}:
            raise ValueError
        conn = http.client.HTTPConnection("127.0.0.1", self.origin.server_port, timeout=3)
        try:
            conn.request("GET",path)
            response = conn.getresponse()
            if response.status != 200 or response.getheader("Content-Type") != "text/html":
                raise ValueError
            return response.read(MAX_BYTES+1)
        finally:
            conn.close()

    def test_three_sources(self):
        rank = choose_plan if REAL_MODEL else lambda stats: 0
        for idx in range(3):
            job = make_job(idx)
            self.registry.register(job, samples())
            token = job["token"]
            batch = collect(job, lambda path: agent.read_page(token,path), threading.Event(), rank)
            self.assertEqual(batch["pages"], 3)
            self.assertEqual([i["language"] for i in batch["items"]], ["fr", "ar"])
            self.assertEqual([i["title"] for i in batch["items"]], ["Transport local","النقل المحلي"])
            self.registry.revoke(token)
        self.assertEqual(self.origin.requests, ["/news/","/news/fr","/news/ar"]*3)
        print("3 sources, 9 pages, 6 articles, Qwen:", REAL_MODEL, flush=True)

    def test_invalid_requests(self):
        job = make_job()
        token = job["token"]
        self.registry.register(job, samples())
        for path in ("/news/not-listed", "/news/../fr", "https://other.invalid/", "//other", "/news/fr?q=1"):
            with self.assertRaises(OSError):
                agent.read_page(token,path)
        with self.assertRaises(OSError):
            agent.read_page(str(uuid4()),"/news/")
        with self.assertRaises(OSError):
            local("/page", json.dumps(dict(token=token,path="/news/",url="other")).encode(),
                  channel=agent.READER)
        with self.assertRaises(ValueError):
            self.registry.register(make_job(), ["/private"])
        self.assertFalse(self.origin.requests)

    def test_delay_budget_and_expiry(self):
        now = 100
        self.registry.clock = lambda: now
        a, b = make_job(), make_job()
        a["scope"]["pages"] = 1
        for job in (a,b):
            self.registry.register(job, samples())
        agent.read_page(a["token"],"/news/")
        with self.assertRaises(OSError):
            agent.read_page(b["token"],"/news/fr")
        now += 2
        with self.assertRaises(OSError):
            agent.read_page(a["token"],"/news/fr")
        agent.read_page(b["token"],"/news/fr")
        now += 2
        with self.assertRaises(OSError):
            agent.read_page(b["token"],"/news/fr")
        now += 45
        with self.assertRaises(OSError):
            agent.read_page(b["token"],"/news/ar")
        with self.assertRaises(ValueError):
            self.registry.renew(b["token"])
        self.assertEqual(len(self.origin.requests), 2)

    def test_refusal(self):
        job = make_job()
        token = job["token"]
        self.registry.register(job, ["/news/redirect","/news/fr"])
        for path in ("/news/redirect", "/news/fr"):
            with self.assertRaises(OSError):
                agent.read_page(token,path)
        self.assertEqual(self.origin.requests, ["/news/redirect"])
        self.assertNotIn(token,self.registry.jobs)

    def test_invalid_body_and_revocation(self):
        for idx,body in enumerate((b"", b"x"*(MAX_BYTES+1), b"\xff")):
            job = make_job(idx)
            self.registry.provider = lambda *_: body
            self.registry.register(job,samples())
            with self.assertRaises(OSError):
                agent.read_page(job["token"],"/news/")
            self.assertNotIn(job["token"],self.registry.jobs)
        job = make_job()
        self.registry.register(job,samples())
        self.registry.revoke(job["token"])
        with self.assertRaises(OSError):
            agent.read_page(job["token"],"/news/")


if __name__ == "__main__":
    unittest.main(verbosity=2)
