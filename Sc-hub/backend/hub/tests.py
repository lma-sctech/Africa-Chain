from datetime import timedelta
import uuid
from django.contrib.auth import get_user_model
from django.test import TestCase, Client, override_settings
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import Source, Publication, Campaign, Schedule, Job
from . import services as s
from .planning import tick


from .test_support import isolate, launch, execute


class Pilot(TestCase):
    def setUp(self):
        isolate(self)
        for key in ("fr", "ar"):
            Source.objects.create(key=key, authorized=True)
        self.selection = {"group": "Pilote"}
        self.key = str(uuid.uuid4())
        execute("claim", {})

    def test_login(self):
        client = Client(enforce_csrf_checks=True)
        get_user_model().objects.create_user(
            "admin", password="test-only", is_staff=True
        )
        self.assertEqual(client.get("/api/v1/dashboard").status_code, 403)
        data = {"username": "admin", "password": "test-only"}
        url = "/api/v1/session"
        self.assertEqual(client.post(url, data).status_code, 403)
        token = client.get(url).json()["csrf"]
        response = client.post(url, data, HTTP_X_CSRFTOKEN=token)
        self.assertEqual(response.json()["user"], "admin")
        self.assertEqual(client.get("/api/v1/dashboard").status_code, 200)
        self.assertEqual(
            client.delete(url, HTTP_X_CSRFTOKEN=response.json()["csrf"]).json()["user"],
            "",
        )
        self.assertEqual(client.get("/api/v1/dashboard").status_code, 403)
        self.assertEqual(client.post("/api/v1/runner/claim", {}).status_code, 403)

    def test_simulated_cycle(self):
        for index in range(3):
            key = str(uuid.uuid4())
            c = launch(self.selection, key)
            self.assertEqual(c.pk, launch(self.selection, key).pk)
            with self.assertRaises(s.Conflict):
                launch(self.selection, self.key)
            for _ in range(2):
                j = execute("claim", {})
                k = j["source"]
                items = [
                    dict(
                        title="Title" + str(n),
                        excerpt="Example",
                        url=f"https://{k}.example.invalid/{n}",
                        language=k,
                        published="2026-12-01",
                        kind="actualité",
                    )
                    for n in (1, 2)
                ]
                if index == 2 and k == "fr":
                    items[0]["title"] = "Correction"
                payload = dict(token=j["token"], items=items)
                execute("batch", payload)
                execute("batch", payload)
                execute("finish", payload)
                with self.assertRaises(s.Conflict):
                    execute("batch", payload)
            c.refresh_from_db()
            self.assertEqual(Publication.objects.count(), 4)
            self.assertEqual(
                sum(t.counts["changed"] for t in c.jobs.all()), int(index == 2)
            )
            s.control(c, "close")
            self.assertFalse(Job.objects.exists())

    def test_rollback_and_timeout(self):
        c = launch(self.selection, self.key)
        j = execute("claim", {})
        with self.assertRaises(ValidationError):
            execute("batch", dict(token=j["token"], items=[{}, {}]))
        self.assertFalse(Publication.objects.exists())
        Job.objects.filter(token=j["token"]).update(
            expires=timezone.now() - timedelta(seconds=2)
        )
        s.sweep()
        self.assertEqual(c.jobs.filter(state="failed").count(), 1)
        s.control(c, "cancel")
        self.assertFalse(Campaign.objects.exists())

    def test_suspended_daily_and_weekly_rules_advance_without_dispatch(self):
        now = timezone.now()
        for freq in ["daily", "weekly"]:
            Schedule.objects.create(
                name=freq, frequency=freq, due=now, selection=self.selection
            )
        tick(now - timedelta(seconds=4), now)
        self.assertFalse(Job.objects.exists())
        self.assertFalse(Campaign.objects.exists())
        self.assertEqual(Schedule.objects.filter(status="Collecte externe bloquée").count(), 2)
        self.assertFalse(Schedule.objects.filter(due__lte=now).exists())

    def test_no_catchup(self):
        now = timezone.now()
        rule = Schedule.objects.create(
            name="test", frequency="once", due=now, selection=self.selection
        )
        tick(None, now)
        rule.refresh_from_db()
        self.assertFalse(rule.enabled)
        self.assertFalse(Campaign.objects.exists())
