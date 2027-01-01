"""Bounded catalogue worker. Pages come only from a separately approved reader."""
import json
import re
import time
from urllib.parse import urlsplit

from scrapy.http import HtmlResponse

from extraction import article_in_scope, extract, local_path
from private_link import MODEL, local


def choose_plan(candidates):
    """Qwen only ranks pre-approved matching sections. No HTML or URLs leave the parser."""
    if not candidates:
        raise ValueError("No valid plan")
    message = json.dumps(candidates)
    request = {"model": MODEL, "stream": False, "think": False, "keep_alive": 0,
               "format": {"type": "object", "properties": {"index": {
                   "type": "integer", "enum": list(range(len(candidates)))}},
                   "required": ["index"], "additionalProperties": False},
               "messages": [{"role": "user", "content":
                   "Pick the zero-based index of the plan with most unique links and fewest duplicates. "
                   + message}], "options": {"temperature": 0, "num_predict": 48}}
    reply = json.loads(local("/api/chat", json.dumps(request).encode(), timeout=120))
    if reply.get("done") is not True:
        raise ValueError("Incomplete inference")
    index = json.loads(reply["message"]["content"])["index"]
    if type(index) is not int or not 0 <= index < len(candidates):
        raise ValueError("Invalid choice")
    return index


def collect(job, read, stop, rank=choose_plan, *, review_target=None):
    if job.get("version") != 2 or not read:
        raise ValueError("No approved reader")
    cfg = job["scope"]
    feed = any(s.get("format") in ("rss", "atom") for s in cfg["sections"])
    url = urlsplit(cfg["url"])
    if (url.scheme != "https" or not url.hostname or url.username is not None
            or url.port not in (None,443) or url.query or url.fragment
            or type(cfg["pages"]) is not int or not (1 if feed else 2) <= cfg["pages"] <= 10
            or type(cfg["delay"]) is not int or not 1 <= cfg["delay"] <= 86400):
        raise ValueError("Invalid scope")
    if feed:
        from feeds import feed_section, parse_feed
        section = feed_section(cfg["sections"])
        if stop.is_set() or cfg["excerpt"] or cfg["kind"] not in ("press", "news"):
            raise ValueError("Invalid feed job")
        stats = {}
        items = parse_feed(read(section["path"]), cfg, stats=stats)
        return {"pages": 1, "items": items, **({"coverage":stats} if stats else {})}
    origin = "https://" + url.netloc
    pages = 0
    next_request = 0

    def page(path):
        nonlocal pages, next_request
        if pages >= cfg["pages"] or stop.wait(max(0, next_request-time.monotonic())):
            raise InterruptedError()
        pages += 1
        body = read(path)
        next_request = time.monotonic() + cfg["delay"]
        if not isinstance(body, bytes) or not 0 < len(body) <= 512 * 1024:
            raise ValueError("Invalid response")
        return HtmlResponse(url=origin+path, body=body, encoding="utf-8")

    plans = []
    stats = []
    for section in cfg["sections"]:
        path = section["path"]
        if not path.startswith("/") or local_path(path, "/", origin) != path:
            raise ValueError("Invalid path")
        if not all(re.fullmatch(r"[\w.#> -]{1,160}", section[key])
                   for key in ("links", "title", "date")):
            raise ValueError("Invalid selector")
        if section.get("excerpt") and not cfg["excerpt"]:
            raise ValueError("Excerpt denied")
        listing = page(path)
        nodes = listing.css(section["links"])
        links = []
        for node in nodes:
            target = local_path(node.attrib.get("href"), path, origin)
            if not article_in_scope(section, target):
                raise ValueError("Outside section")
            if target not in links:
                links.append(target)
        if links:
            plans.append((section, listing.text, links))
            stats.append(dict(unique=len(links), duplicates=len(nodes)-len(links)))
        if pages >= cfg["pages"] - 1 or (plans and not job["discover"]):
            break
    if not plans:
        raise ValueError("Structure changed")
    section, listing, links = plans[rank(stats) if job["discover"] else 0]
    if review_target is not None:
        if review_target not in links or cfg["pages"] != 2 or len(cfg["sections"]) != 1:
            raise ValueError("Outside review")
        links = [review_target]
    items = []
    for path in links[:cfg["pages"]-pages]:
        detail = page(path)
        values, _, errors = extract(section, listing, detail.text, origin=origin,
                                     allow_excerpt=cfg["excerpt"])
        if errors or path not in values["links"]:
            raise ValueError("Invalid article")
        lang = (detail.css("html::attr(lang)").get() or "").lower().split("-")[0]
        if lang not in cfg["languages"]:
            raise ValueError("Invalid language")
        kind = {"news": "actualité", "press": "communiqué"}.get(cfg["kind"])
        if not kind:
            kind = detail.css('meta[name="article-kind"]::attr(content)').get()
        if kind not in ("actualité", "communiqué"):
            raise ValueError("Unknown kind")
        items.append(dict(url=origin+path, language=lang, kind=kind,
                          title=values["title"], published=values["date"].isoformat(),
                          excerpt=values.get("excerpt", "")))
    return {"pages": pages, "items": items}
