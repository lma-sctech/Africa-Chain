from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Site, Source


class CatalogueTests(TestCase):
    path = "/api/v1/sources/catalogue"

    def setUp(self):
        self.client.force_login(
            get_user_model().objects.create_user("pilot", is_staff=True)
        )
        self.data = dict(
            name="Test",
            url="https://WWW.Example.org:443",
            group="Groupe",
            languages=["fr", "ar"],
            kind="both",
            priority="normal",
            pages=50,
            delay=10,
        )

    def send(self, **patch):
        return self.client.post(
            self.path, {**self.data, **patch}, content_type="application/json"
        )

    def test_crud(self):
        saved = self.send()
        self.assertEqual(saved.status_code, 201)
        item = saved.json()
        self.assertEqual(item["url"], "https://www.example.org/")
        self.assertEqual(self.send(url=item["url"]).status_code, 400)
        self.assertEqual(self.send(**dict(item, archived=True)).status_code, 200)
        self.assertEqual(self.send(**item).status_code, 409)
        self.assertTrue(Site.objects.get().archived)
        self.assertFalse(Source.objects.exists())

    def test_invalid(self):
        for url in [
            "http://127.0.0.1",
            "file:///etc",
            "http://localhost",
            "https://example.org/?key=1",
            "https://user@example.org",
            "http://192.168.1.1",
            "https://[::1]/",
        ]:
            self.assertEqual(self.send(url=url).status_code, 400)
        for body in [dict(pages=0), dict(delay=0), dict(languages=[])]:
            self.assertEqual(self.send(**body).status_code, 400)
        self.assertFalse(Site.objects.exists())

    def test_preview_does_not_authorize(self):
        item = self.send(languages=["fr", "ar", "en"], blockers=[]).json()
        self.assertEqual(item["languages"], ["ar", "en", "fr"])
        self.assertEqual(item["blockers"], ["privacy", "authorization", "qualification", "section"])
        self.assertEqual(self.client.get("/api/v1/dashboard").json()["catalogue_count"], 1)
        self.assertEqual(self.send(**dict(item, archived=True)).json()["blockers"], ["archived"])
        self.assertEqual(self.client.get("/api/v1/dashboard").json()["catalogue_count"], 0)
        self.assertFalse(Source.objects.exists())

    def test_excluded_domain(self):
        item = self.send(url="https://test.gov.ma/news").json()
        self.assertIn("excluded_domain", item["blockers"])
        self.assertNotIn("section", item["blockers"])
