#!/usr/bin/env python3
"""Acceptance probe via Next.js, private development instance only."""

import json
import os
import sys
import urllib.request
from http.cookiejar import CookieJar

if len(sys.argv) > 1:
    raise SystemExit("Contrôle en lecture seule, sans options.")
config = os.environ
c = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
base = "http://127.0.0.1:3170/api/v1/"
csrf = ""


def call(route, body=None, method=None):
    req = urllib.request.Request(
        base + route,
        json.dumps(body).encode() if body else None,
        {
            "Origin": "http://127.0.0.1:3170",
            "Content-Type": "application/json",
            "X-CSRFToken": csrf,
        },
        method=method,
    )
    with c.open(req, timeout=10) as response:
        return json.load(response)


csrf = call("session")["csrf"]
csrf = call("session", {"username": "admin", "password": config["INITIAL_PASSWORD"]})[
    "csrf"
]
if __name__ == "__main__":
    try:
        board = call("dashboard")
        print(
            "Online",
            board["online"],
            "sources",
            board["catalogue_count"],
            "items",
            len(board["publications"]),
        )
        print("Campaign active", bool(board["campaign"]))
    finally:
        call("session", method="DELETE")
