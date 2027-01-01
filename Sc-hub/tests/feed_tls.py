"""Isolated TLS exercise for the v2 reader. Loopback only, no public destinations."""
import datetime as dt
import http.client
import http.server
import ipaddress
import os
import ssl
import tempfile
import threading
import unittest
from pathlib import Path
from uuid import uuid4

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

import agent_v2 as agent
from private_link import isolated
from reader import Registry, server, MAX_BYTES

HOST = "127.0.0.1"
FEEDS = {
    "/feed/fr": ("application/rss+xml", '<rss version="2.0"><channel><language>fr</language></channel></rss>'),
    "/feed/ar": ("application/atom+xml", '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="ar"><title>اختبار</title></feed>'),
    "/feed/en": ("application/rss+xml", '<rss version="2.0"><channel><language>en</language></channel></rss>'),
}


def contexts(folder, wrong_name=False):
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "fixture.invalid")])
    now = dt.datetime.now(dt.timezone.utc)
    address = ipaddress.ip_address("127.0.0.2" if wrong_name else HOST)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - dt.timedelta(minutes=1))
            .not_valid_after(now + dt.timedelta(minutes=5))
            .add_extension(x509.SubjectAlternativeName([x509.IPAddress(address)]), False)
            .sign(key, hashes.SHA256()))
    pem = cert.public_bytes(serialization.Encoding.PEM)
    bundle = Path(folder, "tls.pem")
    bundle.write_bytes(pem + key.private_bytes(serialization.Encoding.PEM,
                       serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(bundle)
    bundle.unlink()
    return context, ssl.create_default_context(cadata=pem.decode())


class Origin(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        self.server.calls.append((self.path, set(k.lower() for k in self.headers)))
        if self.path == "/feed/redirect":
            self.send_response(302)
            self.send_header("Location", "/feed/fr")
            self.end_headers()
            return
        mime, text = FEEDS.get(self.path, ("text/html", "unexpected"))
        body = text.encode()
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class FeedTLS(unittest.TestCase):
    def start(self, service):
        thread = threading.Thread(target=service.serve_forever, args=(0.05,), daemon=True)
        thread.start()
        self.addCleanup(service.server_close)
        self.addCleanup(thread.join, 2)
        self.addCleanup(service.shutdown)

    def setup_reader(self, wrong_name=False):
        self.assertTrue(isolated())
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        ctx, self.trust = contexts(tmp.name, wrong_name)
        self.origin = http.server.HTTPServer((HOST, 0), Origin)
        self.origin.socket = ctx.wrap_socket(self.origin.socket, server_side=True)
        self.origin.calls = []
        self.start(self.origin)
        self.addCleanup(setattr, agent, "READER", agent.READER)
        agent.READER = os.path.join(tmp.name, "reader.sock")
        self.registry = Registry(self.fetch)
        self.start(server(agent.READER, self.registry))

    def fetch(self, host, path):
        if host not in {"fr.invalid", "ar.invalid", "en.invalid"}:
            raise ValueError
        conn = http.client.HTTPSConnection(HOST, self.origin.server_port,
                                           context=self.trust, timeout=3)
        try:
            conn.request("GET", path)
            response = conn.getresponse()
            if response.status != 200 or response.getheader("Content-Type") not in {
                "application/rss+xml", "application/atom+xml"
            }:
                raise ValueError
            return response.read(MAX_BYTES + 1)
        finally:
            conn.close()

    def grant(self, path, lang="fr"):
        token = str(uuid4())
        self.registry.register(dict(token=token, version=2, scope=dict(
            url=f"https://{lang}.invalid/", pages=1, delay=1,
            sections=[{"path": "/feed/"}])), [path])
        return token

    def test_three_feeds(self):
        self.setup_reader()
        for path, (_, expected) in FEEDS.items():
            token = self.grant(path, path[-2:])
            self.assertEqual(agent.read_page(token, path), expected.encode())
        self.assertEqual(self.origin.calls, [(p, {"host", "accept-encoding"}) for p in FEEDS])

    def rejected(self, path):
        token = self.grant(path)
        with self.assertRaises(OSError):
            agent.read_page(token, path)
        self.assertNotIn(token, self.registry.jobs)

    def test_untrusted(self):
        self.setup_reader()
        self.trust = ssl.create_default_context()
        self.rejected("/feed/fr")
        self.assertFalse(self.origin.calls)

    def test_wrong_identity(self):
        self.setup_reader(wrong_name=True)
        self.rejected("/feed/fr")
        self.assertFalse(self.origin.calls)

    def test_redirect(self):
        self.setup_reader()
        self.rejected("/feed/redirect")
        self.assertEqual([p for p, _ in self.origin.calls], ["/feed/redirect"])

    def test_html(self):
        self.setup_reader()
        self.rejected("/feed/html")
        self.assertEqual(len(self.origin.calls), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
