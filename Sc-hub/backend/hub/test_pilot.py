import uuid
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.exceptions import ValidationError
from . import pilot, services
from .models import Campaign, Job, Publication, Site, Source


class PilotTests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_user("pilot", is_staff=True))
        services.execute("claim", {"isolated": True})
        self.sites = [Site.objects.create(
            name=str(i), url=f"https://{i}.invalid/", languages=["fr"], kind="news",
            group="Test", priority="normal", pages=50, delay=10,
            qualification=dict(version=1, validated_version=1, evidence="test", reviewed="test",
                               rights="allowed", sections=[dict(path="/news/", title="h1",
                                                                links="a", date="time")]))
            for i in range(4)]
        self.selection = dict(ids=[s.pk for s in self.sites[:3]],
                              revisions={str(s.pk): s.updated.isoformat() for s in self.sites[:3]})
        self.key = str(uuid.uuid4())

    def test_reading(self):
        from django.utils import timezone
        source = Source.objects.create(site=self.sites[0], key="s123", attribution="Crédit")
        source.full_clean(exclude=["updated"])
        item = Publication.objects.create(source=source, title="Test", language="fr",
            url=self.sites[0].url, published="2026-12-01", kind="actualité",
            seen=timezone.now(), changed=timezone.now())
        def toggle(ids, field):
            return self.client.post("/api/v1/publications/reading",
                {"ids": ids, "field": field, "value": True}, content_type="application/json")
        def entry():
            return self.client.get("/api/v1/dashboard").json()["publications"][0]
        self.assertEqual(toggle([item.pk, item.pk], "read").status_code, 400)
        self.assertFalse(entry()["is_read"])
        for field in ("read", "favorite"):
            self.assertEqual(toggle([item.pk], field).status_code, 200)
        self.assertTrue(entry()["favorite"] and entry()["is_read"])
        self.assertEqual(entry()["source__attribution"], "Crédit")
        self.client.force_login(get_user_model().objects.create_user("other", is_staff=True))
        self.assertFalse(entry()["favorite"] or entry()["is_read"])

    @patch("hub.pilot.policy_ready", return_value=True)
    def test_manual_range(self, _):
        for i in range(4,10):
            site=self.sites[0]
            self.sites.append(Site.objects.create(name=str(i),url=f"https://{i}.invalid/",
                group="Test",priority="normal",pages=1,delay=5,kind="news",languages=["fr"]))
        for site in self.sites:
            site.qualification=dict(version=1,validated_version=1,rights="allowed",reviewed="ok",evidence="ok",
                                    sections=[dict(format="rss",path="/feed",article_root="/news/")])
            site.save()
        ids=[s.pk for s in self.sites]
        window=dict(start="2025-01-01",end="2025-01-10")
        for size in (1,2,4,10):
            report=pilot.preview(dict(ids=ids[:size],period=window))
            self.assertTrue(report["ready"])
            self.assertEqual(report["required"],size)
        for invalid in (None,{},dict(start="2025-02-30",end="2025-03-01"),
                        dict(start="2025-01-02",end="2025-01-01"),dict(start="2025-01-01",end="9999-12-31")):
            with self.assertRaises(ValidationError):
                pilot.preview(dict(ids=ids,period=invalid))
        selection=dict(ids=ids,revisions=report["revisions"],period=window)
        services.launch(selection,self.key)
        self.assertEqual(Job.objects.count(),10)
        job=services.execute("claim",dict(version=2,isolated=True))
        self.assertEqual(job["scope"]["period"],window)
        data=dict(token=job["token"],version=2,pages=1,items=[])
        with self.assertRaises(ValidationError):
            services.execute("batch",data)
        services.execute("batch",dict(data,coverage=dict(scanned=10,matched=0,starts_late=1)))
        self.assertEqual(Job.objects.get(pk=job["job"]).counts["scanned"],10)
        self.assertFalse(Publication.objects.exists())

    def test_closed(self):
        result = self.client.post("/api/v1/campaigns/preview", {"selection":{"pilot":True}},
                                  content_type="application/json").json()
        self.assertFalse(result["ready"])
        self.assertEqual(result["ids"], [])
        self.assertFalse(Source.objects.exists())
        with self.assertRaises(services.Conflict):
            services.launch(self.selection, self.key)
        self.assertFalse(Campaign.objects.exists())
        self.assertEqual(self.client.post("/api/v1/sources", {"key":"fr","authorized":True},
                                         content_type="application/json").status_code, 404)
        for ids in ([], [True], [1,1], [99999], list(range(1,12))):
            with self.assertRaises(ValidationError):
                pilot.preview({"ids": ids})

    @patch("hub.pilot.policy_ready", return_value=True)
    def test_bounded_cycle(self, _):
        Site.objects.filter(pk__in=[self.sites[3].pk, self.sites[1].pk]).update(priority="high")
        report = pilot.preview({"pilot":True})
        self.assertCountEqual(report["ids"][:2], [self.sites[3].id,self.sites[1].id])
        self.assertEqual(report["pages"], 30)
        c = services.launch(self.selection, self.key)
        self.assertEqual(services.launch(self.selection, self.key).id, c.id)
        self.assertEqual(Job.objects.count(), 3)
        for i in range(3):
            job = services.execute("claim", dict(version=2, isolated=True))
            self.assertEqual(job["scope"]["pages"], 10)
            self.assertFalse(services.execute("claim", dict(version=2, isolated=True)))
            item = dict(title="Titre", published="2026-12-30", language="fr", kind="actualité",
                        url=job["scope"]["url"]+"news/test", excerpt="")
            batch = dict(token=job["token"], version=2, items=[item] if i else [], pages=2)
            for bad in (dict(pages=11), dict(items=[dict(item,excerpt="non")]),
                        dict(items=[dict(item,url="https://outside.invalid/x")])):
                with self.assertRaises(ValidationError):
                    services.execute("batch", {**batch, **bad})
            services.execute("batch", batch)
            services.execute("batch", batch)
            services.execute("finish", dict(version=2, token=job["token"]))
        self.assertEqual(Publication.objects.count(), 2)
        c.refresh_from_db()
        self.assertTrue(c.review)
        services.control(c, "close")
        self.assertFalse(Job.objects.exists())

    @patch("hub.pilot.policy_ready", return_value=True)
    def test_revocation(self, _):
        site = self.sites[0]
        site.save()
        with self.assertRaises(services.Conflict):
            services.launch(self.selection, self.key)
        self.selection["revisions"][str(site.id)] = site.updated.isoformat()
        services.launch(self.selection,self.key)
        site.archived = True
        site.save()
        self.assertFalse(services.execute("claim", dict(version=2,isolated=True)))
        self.assertEqual(Job.objects.filter(state="failed").count(),1)
