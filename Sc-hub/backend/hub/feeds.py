"""Metadata only. Same module shipped to the isolated reader and Django."""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from email.utils import parsedate_to_datetime
import re
from urllib.parse import urlsplit

from lxml import etree

ATOM = "{http://www.w3.org/2005/Atom}"
XML = "{http://www.w3.org/XML/1998/namespace}"
MAX_ITEMS = 10


def feed_section(sections):
    if not any(s.get("format") in ("rss", "atom") for s in sections):
        return None
    section = sections[0]
    root = section.get("article_root", "")
    path = section.get("path", "")
    if (len(sections) != 1 or any(section.get(k) for k in
                                  ("links", "title", "date", "next_page", "excerpt"))
            or not root.endswith("/") or root == "/" or path == "/"
            or any(not re.fullmatch(r"/[\w./~-]{1,399}", p) or "//" in p
                   or {".", ".."}.intersection(p.split("/")) for p in (root, path))):
        raise ValueError("Invalid feed scope")
    return section


def article_path(url, source, section):
    origin = urlsplit(source)
    prefix = "https://" + origin.netloc
    if (origin.scheme != "https" or not origin.hostname or origin.username is not None
            or origin.port not in (None, 443) or len(url) > 700 or not url.startswith(prefix + "/")):
        raise ValueError("Invalid origin")
    path = url[len(prefix):]
    if (not path.startswith(section["article_root"]) or path in (section["path"], section["article_root"])
            or not re.fullmatch(r"/[\w./~-]+", path) or "//" in path
            or {".", ".."}.intersection(path.split("/"))):
        raise ValueError("Outside feed scope")
    return path


def timestamp(text, atom):
    if re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)", text):
        return datetime.fromisoformat(text)
    if not atom and re.fullmatch(
        r"(?:[A-Za-z]{3}, )?\d{1,2} [A-Za-z]{3} \d{4} \d\d:\d\d(?::\d\d)? (?:GMT|UT|[+-]\d{4})", text
    ):
        return parsedate_to_datetime(text)
    raise ValueError("Invalid publication date")


def single(node, name, required=True):
    children = node.findall(name)
    if not children and not required:
        return ""
    if len(children) != 1 or len(children[0]):
        raise ValueError("Missing or ambiguous metadata")
    return " ".join((children[0].text or "").split())


def parse_feed(raw, cfg, *, stats=None):
    section = feed_section(cfg["sections"])
    if not section or cfg["excerpt"] or cfg["kind"] not in ("press", "news"):
        raise ValueError("Feed requires an explicit kind without excerpts")
    if not isinstance(raw, bytes) or not 0 < len(raw) <= 512 * 1024:
        raise ValueError("Invalid feed size")
    text = raw.decode("utf-8-sig")
    if "\0" in text or re.search(r"<!DOCTYPE|<!ENTITY|<\?(?!xml\s)", text, re.I):
        raise ValueError("Unsafe XML")
    parser = etree.XMLParser(encoding="utf-8", resolve_entities=False, load_dtd=False,
                             no_network=True, huge_tree=False, remove_comments=True)
    root = etree.fromstring(raw, parser)
    if root.getroottree().docinfo.doctype or any(XML+"base" in n.attrib for n in root.iter()):
        raise ValueError("Unsupported XML")
    atom = section["format"] == "atom"
    ns = ATOM if atom else ""
    if atom and root.tag == ATOM+"feed":
        channel = root
        entries = root.findall(ATOM+"entry")
    elif not atom and root.tag == "rss" and root.get("version") == "2.0" and len(root.findall("channel")) == 1:
        channel = root.find("channel")
        entries = channel.findall("item")
    else:
        raise ValueError("Wrong format")
    if not 1 <= len(entries) <= 500:
        raise ValueError("Invalid entry count")
    default = channel.get(XML+"lang") or root.get(XML+"lang") or single(channel, "language", False)
    result, instants = {}, {}
    window = cfg.get("period")
    for entry in entries:
        title = single(entry, ns+"title")
        lang = entry.get(XML+"lang", default).lower()
        if (not re.fullmatch(r"(fr|ar|en)(-[a-z0-9]+)*", lang)
                or lang.split("-")[0] not in cfg["languages"] or not 0 < len(title) <= 240
                or "<" in title or ">" in title):
            raise ValueError("Invalid title or language")
        if atom:
            links = [l for l in entry.findall(ATOM+"link") if l.get("rel", "alternate") == "alternate"]
            if len(links) != 1 or entry.find(ATOM+"title").get("type", "text") != "text":
                raise ValueError("Invalid Atom metadata")
            url = links[0].get("href", "")
            key = "published" if entry.find(ATOM+"published") is not None else "updated"
            date = single(entry, ATOM+key)
        else:
            url = single(entry, "link")
            date = single(entry, "pubDate")
        path = article_path(url, cfg["url"], section)
        instant = timestamp(date, atom)
        if instant.tzinfo is None:
            instant = instant.replace(tzinfo=timezone.utc)
        day = instant.astimezone(ZoneInfo("Africa/Casablanca")).date() if window else instant.date()
        item = dict(url=url, language=lang.split("-")[0], title=title, excerpt="",
                    published=day.isoformat(),
                    kind="communiqué" if cfg["kind"] == "press" else "actualité")
        if result.setdefault(path, item) != item:
            raise ValueError("Conflicting duplicate")
        instants[path] = max(instant, instants.get(path, instant))
    if not window:
        return list(result.values())[:MAX_ITEMS]
    ordered = sorted(result, key=instants.get, reverse=True)
    matched = [result[p] for p in ordered if window["start"] <= result[p]["published"] <= window["end"]]
    if stats is not None:
        stats.update(scanned=len(result), matched=len(matched),
                     starts_late=int(result[ordered[-1]]["published"] > window["start"]))
    return matched[:MAX_ITEMS]
