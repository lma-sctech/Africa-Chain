from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from .models import Health
from .monitor import record


class Monitoring(TestCase):
    status = "/api/v1/infrastructure/status"

    def runner(self, action, **data):
        return self.client.post(
            "/api/v1/runner/" + action,
            {"version": 1, **data},
            content_type="application/json",
            HTTP_AUTHORIZATION="Bearer " + settings.RUNNER_TOKEN,
        )

    def test_restricted(self):
        self.assertEqual(self.client.get(self.status).status_code, 403)
        self.assertEqual(self.client.post("/api/v1/runner/status", {}).status_code, 403)
        self.client.force_login(get_user_model().objects.create_user("reader"))
        self.assertEqual(self.client.get(self.status).status_code, 403)

    def test_freshness(self):
        record("clock")
        self.assertEqual(
            self.runner(
                "status",
                vpn="online",
                link="connected",
                path="relay",
                error="",
                extra="ignore",
            ).status_code,
            200,
        )
        node = dict(
            memory=100, disk=9000, cpu=12.0, ollama=True, scrapy=True, qwen="ready"
        )
        self.assertEqual(self.runner("claim", metrics=node).status_code, 200)
        self.client.force_login(
            get_user_model().objects.create_user("dev", is_staff=True)
        )
        state = self.client.get(self.status).json()
        self.assertEqual(state["node"], node)
        self.assertTrue(state["online"] and state["clock"])
        self.assertNotIn("extra", state["host"])
        Health.objects.update(seen=timezone.now() - timedelta(minutes=2))
        state = self.client.get(self.status).json()
        self.assertIsNone(state["host"])
        self.assertIsNone(state["node"])
        self.assertFalse(state["clock"])

    def test_bad_measurement(self):
        self.assertEqual(self.runner("claim", metrics={"cpu": 101}).status_code, 400)
        self.assertFalse(Health.objects.exists())

    def test_host_gap_invalidates_old_diagnostic(self):
        from .privacy import state
        host = dict(vpn="online", link="connected", path="direct", error="")
        self.runner("status", **host)
        self.runner("claim", isolated=True)
        record("verification", {"ok": True})
        Health.objects.filter(name="host").update(seen=timezone.now()-timedelta(seconds=36))
        self.assertEqual(state()["reason"], "offline")
        self.runner("status", **host)
        self.assertEqual(state()["reason"], "unverified")
