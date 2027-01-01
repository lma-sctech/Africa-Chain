"""Offline checks inside the running collector. No outbound connection needed."""
import json
import socket
from private_link import isolated, local, MODEL

assert isolated()
print("Only loopback")
for family, addr in ((socket.AF_INET,"192.0.2.1"),(socket.AF_INET6,"2001:db8::1")):
    try:
        with socket.socket(family, socket.SOCK_DGRAM) as sock:
            sock.connect((addr,443))
    except OSError:
        print("No route", family)
    else:
        raise AssertionError("Unexpected route")
for path in ["/api/pull", "/api/v1/session", "/api/v1/runner/status", "https://example.invalid"]:
    try:
        local(path, b"{}")
    except OSError:
        continue
    raise AssertionError("Unexpected local access")
print("Restricted relay")
data = {"model":MODEL, "stream":False,"think":False, "keep_alive":0,
        "messages":[{"role":"user","content":"Reply with OK only."}],
        "options":{"num_predict":12}}
response = json.loads(local("/api/chat", json.dumps(data).encode(),timeout=180))
assert response["done"] and response["message"]["content"].strip()
print("Qwen local response verified")
