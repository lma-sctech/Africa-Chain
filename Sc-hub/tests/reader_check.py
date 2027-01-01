"""Ubuntu acceptance only. No catalogue, production token or caller-defined origin."""
import ipaddress
import os
from pathlib import Path
import socket
import sys
import threading
import time
from uuid import uuid4

from private_link import isolated, probe
from reader import Registry, server

BUS = Path("/catalogue")
PATH = "/api/ip"
STAGES = ("online", "dns_failure", "disconnected")


def serve():
    expected = str(ipaddress.IPv4Address(os.environ["CHECK_GATEWAY"]))
    resolve = socket.getaddrinfo
    stage = None
    trace = []

    def scoped_lookup(host, port, *args, **kwargs):
        if (host, port) != ("tor-gateway", 8118):
            trace.append("unexpected")
            raise OSError("Unexpected lookup")
        if stage == "dns_failure":
            trace.append("failure")
            raise socket.gaierror("Acceptance test")
        addresses = resolve(host, port, *args, **kwargs)
        if not addresses or any(a[4][:2] != (expected, 8118) for a in addresses):
            raise OSError("Gateway changed")
        trace.append("gateway")
        return addresses

    def audit(event, args):
        if event == "socket.connect" and args[0].family != socket.AF_UNIX:
            if args[1] != (expected, 8118):
                trace.append("unexpected")
                raise OSError("Unexpected destination")
            trace.append("connect")

    def fixed(host, path):
        if (host, path) != ("check.torproject.org", PATH):
            raise ValueError("Unexpected scope")
        if not probe():
            raise ValueError("Negative verdict")
        return b"verified"

    socket.getaddrinfo = scoped_lookup
    sys.addaudithook(audit)
    registry = Registry(fixed)
    with server(BUS / "reader.sock", registry) as srv:
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        for stage in STAGES:
            trace.clear()
            token = str(uuid4())
            registry.register(dict(version=2, token=token, scope=dict(
                url="https://check.torproject.org/", pages=1, delay=1,
                sections=[{"path": PATH}])), [PATH])
            tmp = BUS / "grant"
            tmp.write_text(token)
            tmp.rename(BUS / stage)
            deadline = time.monotonic() + 42
            while time.monotonic() < deadline:
                with registry.lock:
                    job = registry.jobs.get(token)
                    if not registry.busy and (not job or job.remaining == 0):
                        break
                time.sleep(.05)
            else:
                raise TimeoutError(stage)
            wanted = ["failure"] if stage == "dns_failure" else ["gateway", "connect"]
            if trace != wanted or (job is not None) != (stage == "online"):
                raise RuntimeError("Unexpected result for " + stage)
            registry.revoke(token)
            time.sleep(1.1)
        (BUS / "passed").touch()
        time.sleep(12)


def client(stage):
    import agent_v2
    if stage not in STAGES or not isolated() or not agent_v2.available():
        raise RuntimeError("Missing isolation or reader")
    for _ in range(50):
        if (BUS / stage).exists():
            break
        time.sleep(.1)
    token = (BUS / stage).read_text()
    try:
        result = agent_v2.read_page(token, PATH)
    except OSError:
        if stage == "online":
            raise
    else:
        if result != b"verified" or stage != "online":
            raise RuntimeError("Unexpected success")
    print(stage, "OK", flush=True)


if __name__ == "__main__":
    os.umask(0o077)
    if sys.argv[1] == "serve":
        serve()
    else:
        client(sys.argv[1])
