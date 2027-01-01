from types import SimpleNamespace
from django.test import SimpleTestCase
from rest_framework.exceptions import ValidationError

from .feeds import parse_feed, feed_section
from .pilot import validate_items
from .qualification import blockers, Review


class FeedTests(SimpleTestCase):
    def setUp(self):
        self.section = dict(name="Flux", format="rss", path="/feed.xml", article_root="/news/")
        self.cfg = dict(url="https://example.invalid/", languages=["fr"], kind="news",
                        pages=3, sections=[self.section], excerpt=False)
        self.job = SimpleNamespace(scope=self.cfg)

    def xml(self, paths=("1", "2")):
        items = "".join(f"<item><title>Titre {p}</title><link>https://example.invalid/news/{p}</link>"
                        "<pubDate>Thu, 31 Dec 2026 10:30:00 GMT</pubDate></item>" for p in paths)
        return ('<rss version="2.0"><channel><language>fr</language>'+items+"</channel></rss>").encode()

    def test_period_before_limit(self):
        self.cfg["period"] = dict(start="2025-12-22",end="2025-12-31")
        parts = []
        for n in range(1,32):
            parts.append(f'<item><title>{n}</title><link>https://example.invalid/news/{n}</link>'
                         f'<pubDate>{n:02d} Dec 2025 12:00:00 GMT</pubDate></item>')
        parts.append('<item><title>Next year</title><link>https://example.invalid/news/32</link>'
                     '<pubDate>31 Dec 2025 23:30:00 GMT</pubDate></item>')
        raw=('<rss version="2.0"><channel><language>fr</language>' + ''.join(parts) + '</channel></rss>').encode()
        stats={}
        items=parse_feed(raw,self.cfg,stats=stats)
        self.assertEqual([i["title"] for i in items],list(map(str,range(31,21,-1))))
        self.assertEqual(stats,dict(scanned=32,matched=10,starts_late=0))
        validate_items(self.job,items,1)
        with self.assertRaises(ValidationError):
            validate_items(self.job,[dict(items[0],published="2025-12-21")],1)
        self.cfg["period"]["start"]="2025-12-01"
        self.assertEqual(parse_feed(raw,self.cfg,stats=stats),items)
        self.assertEqual(stats["matched"],31)
        self.cfg["period"]=dict(start="2025-11-01",end="2025-11-30")
        self.assertEqual(parse_feed(raw,self.cfg,stats=stats),[])
        self.assertEqual(stats["starts_late"],1)
        validate_items(self.job,[],1)

    def test_budget(self):
        items = parse_feed(self.xml([1, *range(1,14)]), self.cfg)
        self.assertEqual(len(items),10)
        self.assertEqual(items[-1]["title"], "Titre 10")
        validate_items(self.job, items, 1)
        for batch, pages in ((items,2), ([],1), (items+items[:1],1), (items[:1]*2,1)):
            with self.assertRaises(ValidationError):
                validate_items(self.job,batch,pages)
        for override in (dict(excerpt="text"),dict(language="en"),dict(url="https://example.invalid/other/1")):
            with self.assertRaises(ValidationError):
                validate_items(self.job,[dict(items[0],**override)],1)

    def test_xml_rejections(self):
        raw = self.xml()
        for sample in [b"<!DOCTYPE rss>"+raw, raw.replace(b"fr",b"ar"),
                       raw.replace(b"31 Dec",b"31 Feb"), raw.replace(b"https:",b"http:"),
                       raw.replace(b"example.invalid",b"other.invalid"),
                       raw.replace(b"<channel>",b'<channel xml:base="https://other.invalid/">'),
                       self.xml(["../x"]), self.xml(["a?x"]), self.xml(["a#b"]),
                       b"x"*(512*1024+1), self.xml([1,1]).replace(b"Titre",b"Autre",1)]:
            with self.assertRaises(ValueError):
                parse_feed(sample, self.cfg)

    def test_review_keeps_policy(self):
        form = Review(data=dict(id=1,updated="v",rights="pending",sections=[self.section]))
        self.assertTrue(form.is_valid(),form.errors)
        site = SimpleNamespace(archived=False, qualification=form.validated_data, **self.cfg)
        self.assertIn("privacy",blockers(site))
        self.assertIn("qualification",blockers(site))
        for sections in ([self.section]*2,[dict(self.section,article_root="/")],
                         [dict(self.section,links="a")],[dict(self.section,path="/../feed")]):
            with self.assertRaises(ValueError):
                feed_section(sections)

    def test_html_still_requires_article_pages(self):
        items = parse_feed(self.xml(),self.cfg)
        self.cfg["sections"] = [dict(path="/news/")]
        with self.assertRaises(ValidationError):
            validate_items(self.job,items,1)
        validate_items(self.job,items,3)
