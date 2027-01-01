from django.test import SimpleTestCase
from .extraction import article_in_scope, published
from .qualification import Section


class PublicFormats(SimpleTestCase):
    def test_public_dates(self):
        for value, expected in [
            ("24 November 2026 Brussels, Belgium", "2026-11-24"),
            ("28 juillet 2026", "2026-07-28"),
            ("18 December 2026", "2026-12-18"),
            ("٢٨ يوليوز ٢٠٢٦", "2026-07-28"),
            ("1er février 2026", "2026-02-01"),
            ("2026-12-18T12:00:00Z", "2026-12-18")
        ]:
            self.assertEqual(published(value).isoformat(), expected)

    def test_invalid(self):
        for value in ("31 février 2026", "18 Nov 26", "28 juillet 2026 au 30 juillet 2026",
                      "18 December 2026 2025", "18 December 2026 updated"):
            with self.assertRaises(ValueError):
                published(value)

    def test_scope(self):
        listing = dict(name="OMD", path="/fr/media/newsroom/2026.aspx")
        path = "/fr/media/newsroom/2026/july/origin-determination-of-remanufactured-and-recycled-goods-wco-publishes-new-study.aspx"
        self.assertFalse(article_in_scope(listing, path))
        row = dict(listing, article_root="/fr/media/newsroom/2026/")
        self.assertTrue(Section(data=row).is_valid())
        self.assertTrue(article_in_scope(row, path))
        for bad in (listing["path"], row["article_root"], path.replace("2026", "20260"),
                    path.replace("july",".."), "//www.wcoomd.org"+path):
            self.assertFalse(article_in_scope(row, bad))
        for root in ("/", "//host/", "/../", "/x", "/x/%2e/", "https://www.wcoomd.org/"):
            self.assertFalse(Section(data=dict(listing,article_root=root)).is_valid())
