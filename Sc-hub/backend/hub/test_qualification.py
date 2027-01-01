from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import TestCase
from .models import Site, Source, Campaign


class QualificationTests(TestCase):
    root = "/api/v1/sources/"

    def post(self, route, data):
        return self.client.post(self.root + route, data, content_type="application/json")

    def setUp(self):
        self.admin = get_user_model().objects.create_user("pilot", is_staff=True)
        self.client.force_login(self.admin)
        self.site = self.post("catalogue", dict(name="Atlas", url="https://atlas.example.org/",
            group="Test", languages=["ar"], kind="news", priority="normal", pages=50, delay=10)).json()
        self.section = dict(name="News", path="/actualites/", title="h1", date="time", links="article a")
        self.plan = dict(id=self.site["id"], updated=self.site["updated"], rights="allowed",
            confirmed=True, evidence="Décision fictive", sections=[self.section])

    def test_access(self):
        self.client.logout()
        for route in ("qualification","simulate"):
            self.assertEqual(self.post(route, self.plan).status_code,403)

    def test_scope(self):
        for changes in (dict(confirmed=False), dict(evidence=""), dict(sections=[]),
                        dict(sections=[self.section,self.section])):
            self.assertEqual(self.post("qualification",{**self.plan,**changes}).status_code,400)
        for change in (dict(path="//other.org"),dict(path="/../x"),dict(path="/%2e%2e"),
                       dict(path="/a?key=x"),dict(title="bad["),dict(excerpt="p")):
            self.assertEqual(self.post("qualification",{**self.plan,
                "sections":[{**self.section,**change}]}).status_code,400)
        self.assertEqual(Site.objects.get().qualification,{})

    def test_version_and_revocation(self):
        result = self.post("qualification",self.plan)
        self.assertEqual(result.status_code,200)
        site = result.json()
        self.assertEqual(site["qualification"]["version"],1)
        self.assertEqual(site["blockers"],["privacy","qualification"])
        self.assertEqual(self.post("qualification",self.plan).status_code,409)
        changed = self.post("catalogue",{**site,"pages":100,"qualification":{"rights":"allowed"}}).json()
        self.assertEqual(changed["qualification"]["rights"],"pending")
        self.assertEqual(changed["qualification"]["version"],2)
        moved = self.post("catalogue",{**changed,"url":"https://other.example.org/"}).json()
        self.assertEqual(moved["qualification"]["sections"],[])
        self.assertFalse(Source.objects.exists() or Campaign.objects.exists())

    def test_refusal_and_exclusion(self):
        denied = self.post("qualification",{**self.plan,"rights":"denied"}).json()
        self.assertIn("denied",denied["blockers"])
        site = self.post("catalogue",{**denied,"url":"https://test.gov.ma/"}).json()
        self.assertEqual(self.post("qualification",{**self.plan,"updated":site["updated"]}).status_code,400)

    @patch("socket.getaddrinfo", side_effect=AssertionError("DNS"))
    def test_offline(self, _):
        data = dict(section=self.section,
                    listing='<article><a href="/1">private-sample</a></article>',
                    detail='<img src="https://example.invalid"><h1>Title</h1><time datetime="2026-12-30"></time>')
        result = self.post("simulate",data)
        self.assertEqual(result.json(), {"counts":{"links":1,"title":1,"date":1},"matched":True})
        self.assertNotIn(b"private-sample",result.content)
        self.assertFalse(self.post("simulate",{**data,"detail":"<h1>Title</h1>"}).json()["matched"])
        self.assertEqual(Site.objects.get().qualification,{})

    @patch("socket.getaddrinfo", side_effect=AssertionError("DNS"))
    def test_structured_sample(self, _):
        from .extraction import extract
        from datetime import date

        listing = ('<article><a href="un">A</a>'
                   '<a href="https://atlas.example.org/actualites/un">B</a></article>')
        for title, stamp in (("Port de Tanger", "30/12/2026"), ("ميناء طنجة", "٣٠/١٢/٢٠٢٦"),
                             ("Port", "2026-12-30T23:30:00-03:00")):
            detail = f'<h1>{title}<script>secret</script></h1><time>{stamp}</time>'
            values, _, errors = extract(self.section, listing, detail, origin=self.site["url"])
            self.assertFalse(errors)
            self.assertEqual(values, dict(links=["/actualites/un"], title=title, date=date(2026,12,30)))
            response = self.post("simulate", dict(site_id=self.site["id"], section=self.section,
                                                 listing=listing, detail=detail))
            self.assertEqual(response.json()["unique_links"], 1)
            self.assertTrue(response.json()["matched"])
            self.assertNotIn(title, str(response.json()))
            self.assertEqual(response["Cache-Control"], "no-store")
        self.assertEqual(Site.objects.get().qualification, {})

    def test_bad_links_and_fields(self):
        for href in ("//other.org", "https://other.org/a", "javascript:alert(1)",
                     "/a?token=secret", "/../x", "/%2e%2e/x", "https://["):
            response = self.post("simulate", dict(site_id=self.site["id"],
                section={**self.section, "excerpt":"p", "next_page":"a.next"},
                listing=f'<article><a href="{href}">A</a></article><a class="next" href="/actualites/">N</a>',
                detail="<h1>A</h1><h1>B</h1><time>2026-02-30</time><p>secret</p>"))
            self.assertFalse(response.json()["matched"])
            self.assertEqual(set(response.json()["errors"]), {"title","date","links","excerpt","next_page"})
            self.assertNotIn(b"secret", response.content)

    def test_optional_fields(self):
        from .extraction import extract
        values, _, errors = extract({**self.section, "excerpt":"p","next_page":"a.next"},
            '<article><a href="/1">A</a></article><a class="next" href="suite">N</a>',
            '<h1>Test</h1><time datetime="2026-12-30"></time><p>Un <b>extrait</b></p>',
            allow_excerpt=True)
        self.assertFalse(errors)
        self.assertEqual(values["next_page"], "/actualites/suite")
        self.assertEqual(values["excerpt"], "Un extrait")
