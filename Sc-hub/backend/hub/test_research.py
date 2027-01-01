from django.contrib.auth import get_user_model
from django.core.management.base import CommandError
from django.test import Client, TestCase

from .management.commands.import_research import seed, synchronize
from .models import Research, Site, Source, Campaign, Job, Publication


class ResearchTests(TestCase):
    def setUp(self):
        self.rows = seed()
        for row in self.rows:
            Site.objects.create(url=row["url"], name=row["document"]["publisher"],
                                group="Test", languages=["fr"], kind="news",
                                priority="normal", pages=10, delay=30)
        self.site = Site.objects.get(url=self.rows[0]["url"])
        self.url = f"/api/v1/sources/{self.site.pk}/research"
        self.user = get_user_model().objects.create_user("admin", is_staff=True)
        self.client.force_login(self.user)

    def test_scope_and_atomicity(self):
        self.assertEqual(synchronize(self.rows)["created"], 18)
        self.assertFalse(Research.objects.exists())
        with self.assertRaises(CommandError):
            synchronize(self.rows + self.rows[:1], True)
        self.assertFalse(Research.objects.exists())
        synchronize(self.rows, True)
        self.assertEqual(synchronize(self.rows, True)["unchanged"], 18)
        overview = self.client.get("/api/v1/sources/research/summary").json()
        self.assertEqual(overview["examined"], 18)
        self.assertEqual(overview["pending"], 18)
        self.assertEqual(overview["reviewed"], 0)

    def test_access(self):
        synchronize(self.rows, True)
        c = Client(enforce_csrf_checks=True)
        self.assertEqual(c.get(self.url).status_code, 403)
        c.force_login(get_user_model().objects.create_user("reader"))
        self.assertEqual(c.get(self.url).status_code, 403)
        c.force_login(self.user)
        self.assertEqual(c.get(self.url).status_code, 200)
        self.assertEqual(c.patch(self.url, {}, content_type="application/json").status_code, 403)
        self.assertEqual(c.post(self.url+"/review", {}).status_code, 403)

    def test_review_protected_and_inert(self):
        synchronize(self.rows, True)
        original = self.client.get(self.url).json()
        data = {"revision": original["revision"], "changes": {"focus": "Correction"}}
        patch = lambda body: self.client.patch(self.url, body, content_type="application/json")
        for invalid in ({"qualified": True}, {"rights": {}}, {"permissions": {}},
                        {"refs":[dict(url="https://127.0.0.1/", label="x", note="x")]}):
            self.assertEqual(patch(dict(data, changes=invalid)).status_code, 400)
        self.assertEqual(patch(data).status_code, 200)
        self.assertEqual(patch(data).status_code, 409)
        result = self.client.post(self.url+"/review", {"revision":2, "review":"reviewed",
                                  "comment":"Relu"}, content_type="application/json")
        self.assertEqual(result.status_code, 200)
        synchronize(self.rows, True)
        current = self.client.get(self.url).json()
        self.assertEqual(current["review"], "reviewed")
        self.assertEqual(current["document"]["focus"], "Correction")
        self.rows[0]["document"]["proposal"] = "Nouveau"
        synchronize(self.rows, True)
        self.assertEqual(self.client.get(self.url).json()["review"], "pending")
        self.site.refresh_from_db()
        self.assertFalse(self.site.qualification)
        for model in (Source, Campaign, Job, Publication):
            self.assertFalse(model.objects.exists())
        self.site.url = "https://example.org/"
        self.site.save()
        self.assertEqual(self.client.get(self.url).status_code, 409)
