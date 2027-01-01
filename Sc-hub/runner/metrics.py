"""Bounded probes of the local model server. Never start inference."""

import json
import shutil
import time
from pathlib import Path
from private_link import local
from importlib.util import find_spec

cache = {}
last = 0
previous = None


def models(endpoint):
    return {m["name"] for m in json.loads(local("/api/" + endpoint, timeout=2))["models"]}


def sample():
    global cache, last, previous
    if cache and time.monotonic() - last < 10:
        return cache
    fields = list(map(int, Path("/proc/stat").read_text().splitlines()[0].split()[1:9]))
    total, idle = sum(fields), sum(fields[3:5])
    cpu = None
    if previous and total > previous[0]:
        cpu = round(
            min(100, max(0, 100 * (1 - (idle - previous[1]) / (total - previous[0])))),
            1,
        )
    previous = (total, idle)
    free = next(
        int(l.split()[1]) // 1024
        for l in Path("/proc/meminfo").read_text().splitlines()
        if l.startswith("MemAvailable:")
    )
    cache = dict(
        cpu=cpu,
        memory=free,
        disk=shutil.disk_usage("/").free // 1048576,
        scrapy=find_spec("scrapy") is not None,
        ollama=False,
        qwen="unknown",
    )
    try:
        model = "qwen3.5:4b"
        present = model in models("tags")
        cache.update(
            ollama=True,
            qwen="loaded"
            if model in models("ps")
            else "ready"
            if present
            else "missing",
        )
    except (OSError, ValueError, KeyError, TypeError):
        pass
    last = time.monotonic()
    return cache
