"""Loopback-only Scrapy throughput probe. No external host, Qwen or database."""

import http.server
import json
import resource
import sys
import threading
import time
import scrapy
from scrapy.crawler import CrawlerProcess

count = int(sys.argv[1])
if count not in (2, 10, 25, 50, 100):
    raise ValueError("Invalid size")


class Site(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True

    def do_GET(self):
        body = f"<html><h1>{self.path}</h1></html>".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class Pages(scrapy.Spider):
    name = "load"

    async def start(self):
        for s in range(count):
            for p in range(50):
                yield scrapy.Request(f"{base}/{s}/{p}")

    def parse(self, response):
        key = response.css("h1::text").get()
        if key is not None and response.url == base + key:
            found.add(key)


found = set()
with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site) as server:
    base = f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    proc = CrawlerProcess(
        {
            "LOG_ENABLED": False,
            "TELNETCONSOLE_ENABLED": False,
            "HTTPPROXY_ENABLED": False,
            "CONCURRENT_REQUESTS": 1,
            "REDIRECT_ENABLED": False,
            "RETRY_ENABLED": False,
            "METAREFRESH_ENABLED": False,
        }
    )
    proc.crawl(Pages)
    started = time.monotonic()
    proc.start()
    duration = time.monotonic() - started
    server.shutdown()
    print(
        json.dumps(
            dict(
                sources=count,
                pages=len(found),
                seconds=round(duration, 2),
                rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            )
        )
    )
    if len(found) != count * 50:
        raise SystemExit(1)
