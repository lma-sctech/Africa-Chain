"""Review two authorized documents offline. No download or model-generated CSS."""
import re
from urllib.parse import urlsplit

from scrapy.http import HtmlResponse
from threading import Event
from catalogue import choose_plan, collect
from extraction import article_in_scope, extract, local_path, published


def selectors(response, tags, preferred):
    seen = set()
    if preferred:
        yield preferred
        seen.add(preferred)
    for tag in tags:
        for node in response.css(tag)[:80]:
            options = []
            for name in node.attrib.get("class", "").split()[:4]:
                if re.fullmatch(r"[a-zA-Z][a-zA-Z_-]{0,45}", name):
                    options.append(tag + "." + name)
            for parent in ("article", "main", "section", "h2", "h3"):
                if node.xpath("ancestor::" + parent):
                    options.append(parent + " " + tag)
            for css in [*options, tag]:
                if css not in seen:
                    yield css
                    seen.add(css)
                    if len(seen) >= 32:
                        return


def scalar(page, tags, configured, is_date=False):
    for css in selectors(page, tags, configured):
        nodes = page.css(css)
        if len(nodes) != 1:
            continue
        value = " ".join(nodes[0].xpath("string(.)").get("").split())
        if is_date:
            try:
                published((nodes[0].attrib.get("datetime") or value).strip())
            except ValueError:
                continue
        elif not value or len(value) > 240:
            continue
        return css
    raise ValueError("date" if is_date else "title")


def analyze(data, rank=choose_plan):
    origin = "https://" + urlsplit(data["url"]).netloc
    section = data["section"]
    path = section["path"]
    target = data["article"]
    listing = HtmlResponse(url=origin + path, body=data["listing"].encode(), encoding="utf-8")
    detail = HtmlResponse(url=origin + target, body=data["detail"].encode(), encoding="utf-8")
    language = (detail.css("html::attr(lang)").get() or "").lower().split("-")[0]
    if language not in data["languages"]:
        raise ValueError("language")
    title = scalar(detail, ("h1", "h2"), section.get("title"))
    date = scalar(detail, ("time",), section.get("date"), True)
    candidates, stats = [], []
    for css in selectors(listing, ("a",), section.get("links")):
        nodes = listing.css(css)
        if not 1 <= len(nodes) <= 256:
            continue
        paths = [local_path(n.attrib.get("href"), path, origin) for n in nodes]
        if target not in paths or any(not article_in_scope(section, p) for p in paths):
            continue
        plan = dict(section, links=css, title=title, date=date)
        values, _, errors = extract(plan, listing.text, detail.text, origin=origin)
        if errors or target not in values["links"] or set(paths) != set(values["links"]):
            continue
        unique = len(set(paths))
        candidates.append(css)
        stats.append(dict(unique=unique, duplicates=len(paths)-unique))
        if len(stats) == 8:
            break
    if not candidates:
        raise ValueError("links")
    index = rank(stats) if len(stats) > 1 else 0
    proposal = dict(title=title, date=date, links=candidates[index])
    replay(data, dict(section, **proposal), language)
    return dict(**proposal, language=language, replayed=True,
                count=stats[index]["unique"], candidates=len(stats))


def replay(data, plan, language):
    """Check the proposed plan with the campaign parser and two single-use inputs."""
    if (data["kind"] not in ("press", "news") or plan.get("format", "html") != "html"
            or plan.get("next_page") or plan.get("excerpt")):
        raise ValueError("analysis")
    target = data["article"]
    pages = {plan["path"]: data["listing"].encode(), target: data["detail"].encode()}
    scope = dict(url=data["url"], sections=[plan], pages=2, delay=1,
                 languages=data["languages"], kind=data["kind"], excerpt=False)
    try:
        batch = collect(dict(version=2, scope=scope, discover=False), pages.pop, Event(),
                        review_target=target)
        if pages or batch["pages"] != 2 or len(batch["items"]) != 1:
            raise ValueError("analysis")
        item = batch["items"][0]
        if (item["language"] != language or item["excerpt"] or not item["title"]
                or urlsplit(item["url"]).path != target or not item["published"]):
            raise ValueError("analysis")
    finally:
        pages.clear()
