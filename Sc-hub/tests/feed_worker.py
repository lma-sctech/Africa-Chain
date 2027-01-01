"""Run in the v2 worker image with no network. No credentials or database."""
import threading
from catalogue import collect
from private_link import isolated

assert isolated()
for lang, name in (("fr","Transport"), ("ar","النقل"), ("en","Shipping")):
    origin = f"https://{lang}.invalid"
    atom = lang == "ar"
    config = dict(url=origin + "/", pages=1, delay=1, languages=[lang],
                  kind="news", excerpt=False, sections=[dict(path="/feed.xml",
                  format="atom" if atom else "rss", article_root="/news/")])
    reads = []

    def read(path):
        reads.append(path)
        entries = []
        for n in (1, 1, 2):
            url = f"{origin}/news/{n}"
            title = f"<title>{name} {n}</title>"
            if atom:
                entries.append(f'<entry>{title}<link href="{url}"/><updated>2026-12-30T12:00:00Z</updated></entry>')
            else:
                entries.append(f"<item>{title}<link>{url}</link><pubDate>Wed, 30 Dec 2026 12:00:00 GMT</pubDate></item>")
        body = "".join(entries)
        if atom:
            return f'<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="{lang}">{body}</feed>'.encode()
        return f'<rss version="2.0"><channel><language>{lang}</language>{body}</channel></rss>'.encode()

    batch = collect({"version":2,"scope":config,"discover":True}, read, threading.Event())
    assert reads == ["/feed.xml"] and batch["pages"] == 1
    assert [i["title"] for i in batch["items"]] == [name+" 1", name+" 2"]
    assert all(i["language"]==lang and not i["excerpt"] for i in batch["items"])
    config["period"]=dict(start="2024-01-01",end="2024-01-10")
    batch=collect({"version":2,"scope":config,"discover":True},read,threading.Event())
    assert not batch["items"] and batch["coverage"]==dict(scanned=2,matched=0,starts_late=1)
    print("PASS",lang,"undated scope and filtered empty batch")
