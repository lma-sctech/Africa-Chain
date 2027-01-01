"""Pure offline extraction. No fetching, persistence or campaign authorization."""
import re
from datetime import date, datetime
from urllib.parse import urljoin, urlsplit

from cssselect import HTMLTranslator
from lxml import html


def document(fragment):
    root = html.fragment_fromstring(
        fragment, create_parent="div", parser=html.HTMLParser(no_network=True, huge_tree=False)
    )
    for node in root.xpath(".//script|.//style|.//template|.//noscript|.//*[@hidden]"):
        node.drop_tree()
    return root


def local_path(value, base, origin):
    # Only simple paths. Never turn a sample into a network request.
    if (not value or len(value) > 700 or value.startswith("//")
            or re.search(r"[\s\x00-\x1f\\?#%]", value)):
        return None
    try:
        url = urlsplit(value)
        if url.scheme or url.netloc:
            if (not origin or url.scheme != "https" or not url.netloc
                    or url.netloc.lower() != urlsplit(origin).netloc.lower()):
                return None
        if not re.fullmatch(r"[\w./~-]+", url.path) or "//" in url.path:
            return None
        if set(url.path.split("/")) & {".", ".."}:
            return None
        path = urljoin(base, url.path)
        return path if len(path) <= 700 else None
    except ValueError:
        return None


def article_in_scope(section, path):
    listing = section["path"]
    root = section.get("article_root") or listing.rstrip("/") + "/"
    return bool(path and path != listing and path != root and root.endswith("/")
                and (root != "/" or listing == "/") and local_path(root, "/", None) == root
                and path.startswith(root) and local_path(path, "/", None) == path)


MONTHS = {
    name: number
    for number, names in enumerate((
        "january janvier يناير", "february février فبراير", "march mars مارس",
        "april avril أبريل", "may mai ماي مايو", "june juin يونيو",
        "july juillet يوليو يوليوز", "august août أغسطس غشت",
        "september septembre سبتمبر شتنبر", "october octobre أكتوبر",
        "november novembre نوفمبر نونبر", "december décembre ديسمبر دجنبر",
    ), 1)
    for name in names.split()
}


def published(value):
    value = value.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", value):
        return datetime.strptime(value, "%d/%m/%Y").date()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return date.fromisoformat(value)
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:\d{2})?", value):
        return datetime.fromisoformat(value).date()
    # Only full dates, optionally followed by a city and country.
    match = re.fullmatch(
        r"([0-9]{1,2}|1er) ([^\W\d_]+) ([0-9]{4})"
        r"(?: [^\W\d_]+(?:[ '’-][^\W\d_]+)*, [^\W\d_]+(?:[ '’-][^\W\d_]+)*)?",
        " ".join(value.casefold().split()),
    )
    if match and match[2] in MONTHS:
        return date(int(match[3]), MONTHS[match[2]], int(match[1].removesuffix("er")))
    raise ValueError


def extract(section, listing, detail, *, origin=None, allow_excerpt=False):
    index, article = document(listing), document(detail)
    result, counts, errors = {}, {}, {}
    for field in ("links", "next_page", "title", "date", "excerpt"):
        selector = section.get(field)
        if not selector:
            if field in ("links", "title", "date"):
                errors[field] = "Sélecteur requis."
            continue
        if field == "excerpt" and not allow_excerpt:
            errors[field] = "Extrait désactivé sur la fiche."
            continue
        link = field in ("links", "next_page")
        root = index if link else article
        nodes = root.xpath(HTMLTranslator().css_to_xpath(selector))
        counts[field] = len(nodes)
        if not nodes or (field != "links" and len(nodes) != 1):
            errors[field] = "Aucune correspondance." if not nodes else "Plusieurs correspondances."
            continue
        if link:
            paths = [local_path(n.get("href"), section["path"], origin) for n in nodes]
            if None in paths or (field == "links" and section.get("article_root")
                                 and any(not article_in_scope(section, p) for p in paths)):
                errors[field] = "Lien absent, externe ou non pris en charge."
                continue
            result[field] = list(dict.fromkeys(paths)) if field == "links" else paths[0]
            continue
        node = nodes[0]
        text = " ".join(node.text_content().split())
        if field == "date":
            try:
                result[field] = published((node.get("datetime") or text).strip())
            except ValueError:
                errors[field] = "Date invalide. Utilisez AAAA-MM-JJ, JJ/MM/AAAA ou un horodatage ISO."
        elif not text or len(text) > (240 if field == "title" else 300):
            errors[field] = "Texte vide ou trop long."
        else:
            result[field] = text
    if result.get("next_page") in [section["path"], *result.get("links", [])]:
        errors["next_page"] = "La pagination pointe sur la liste courante ou un article."
    return result, counts, errors
