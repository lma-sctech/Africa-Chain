from datetime import timedelta
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from . import services, privacy, planning
from .models import Agent, Health, Source, Schedule, Campaign
from .monitor import record


class PrivacyTests(TestCase):
    url = "/api/v1/infrastructure/verify"

    def setUp(self):
        self.user = get_user_model().objects.create_user("test", is_staff=True)
        record("host", {"vpn": "online", "link": "connected", "error": ""})
        services.execute("claim", {"isolated": True})

    def test_reader_proof_bound_to_current_instance(self):
        from uuid import uuid4
        from .pilot import policy_ready
        reader = str(uuid4())
        signal = dict(version=2, isolated=True, catalogue_transport=True,
                      reader_instance=reader, reader_id=reader)
        services.execute("claim", signal)
        privacy.request_check()
        nonce = services.execute("claim", signal)["check"]
        signal["reader_verified"] = nonce
        services.execute("claim", dict(signal, verification={"ok": True, "nonce": nonce}))
        self.assertTrue(policy_ready(privacy.state()))
        services.execute("claim", dict(signal, reader_verified=None))
        self.assertFalse(policy_ready(privacy.state()))
        services.execute("claim", signal)
        self.assertFalse(policy_ready(privacy.state()))

    def test_failed_probe_survives_next_poll(self):
        from uuid import uuid4
        reader = str(uuid4())
        signal = dict(version=2, isolated=True, catalogue_transport=True,
                      reader_instance=reader, reader_id=reader)
        services.execute("claim", signal)
        privacy.request_check()
        nonce = services.execute("claim", signal)["check"]
        services.execute("claim", dict(signal, verification={"ok": False, "nonce": nonce}))
        services.execute("claim", signal)
        self.assertEqual(privacy.state()["reason"], "gateway")
        self.assertFalse(privacy.state()["collection_allowed"])

    def test_feed_validation_is_closed(self):
        from types import SimpleNamespace
        from .qualification import blockers
        site = SimpleNamespace(url="https://test.invalid/", archived=False,
                               qualification={"sections":[{"format":"rss","path":"/"}]})
        self.assertIn("qualification", blockers(site))

    def test_access(self):
        self.assertEqual(self.client.post(self.url).status_code, 403)
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(self.url).status_code, 202)
        self.assertEqual(self.client.post(self.url).status_code, 202)
        self.assertEqual(privacy.state()["state"], "checking")
        job = services.execute("claim", {"isolated": True})
        self.assertEqual(services.execute("claim", {"isolated": True}), {})
        with self.assertRaises(ValidationError):
            services.execute("claim", {"isolated": True, "verification": {"nonce": "x", "ok": True}})
        services.execute("claim", {"isolated": True, "verification": {
            "nonce": job["check"], "ok": True, "address": "private-canary"}})
        result = privacy.state()
        self.assertTrue(result["gateway_available"])
        self.assertFalse(result["collection_allowed"])
        self.assertNotIn("private-canary", str(list(Health.objects.values())))
        Health.objects.filter(name="verification").update(seen=timezone.now()-timedelta(seconds=301))
        self.assertIsNone(privacy.state()["gateway_available"])

    def test_offline(self):
        Health.objects.update(seen=timezone.now()-timedelta(seconds=36))
        self.assertEqual(privacy.state()["state"], "offline")
        with self.assertRaises(services.Conflict):
            privacy.request_check()

    def test_v2_is_not_collection_authorization(self):
        from .pilot import policy_ready
        services.execute("claim", {"isolated":True, "version":2, "catalogue_transport":False})
        record("verification", {"ok":True})
        state = privacy.state()
        self.assertEqual(state["agent_version"], 2)
        self.assertFalse(state["catalogue_transport"])
        self.assertFalse(policy_ready(state))
        services.execute("claim", {"isolated":True, "version":1, "catalogue_transport":True})
        self.assertFalse(privacy.state()["catalogue_transport"])

    def test_agent_gap_invalidates_previous_success(self):
        record("verification", {"ok": True})
        Agent.objects.update(seen=timezone.now()-timedelta(seconds=31))
        self.assertEqual(privacy.state()["reason"], "offline")
        services.execute("claim", {"isolated": True})
        self.assertEqual(privacy.state()["reason"], "unverified")

    def test_missing_signal_clears_check(self):
        privacy.request_check()
        services.execute("claim", {})
        self.assertEqual(privacy.state()["reason"], "isolation")
        self.assertFalse(Health.objects.filter(name="check").exists())

    def test_success_hidden_while_check_pending(self):
        record("verification", {"ok": True})
        Health.objects.filter(name="verification").update(seen=timezone.now()-timedelta(seconds=40))
        privacy.request_check()
        self.assertIsNone(privacy.state()["last_verified"])
        Health.objects.filter(name="check").update(seen=timezone.now()-timedelta(seconds=36))
        self.assertEqual(privacy.state()["reason"], "unverified")

    def test_missing_isolation(self):
        services.execute("claim", {"isolated": False})
        self.assertFalse(privacy.state()["collection_allowed"])
        with self.assertRaises(services.Conflict):
            privacy.request_check()

    def test_no_external_job(self):
        Source.objects.create(key="external", authorized=True)
        with self.assertRaises(ValidationError):
            services.launch({"keys":["external"]}, "bad")
        with self.assertRaises(ValidationError):
            planning.configure({"selection": {"group": "Pilote"}})
        now = timezone.now()
        rule = Schedule.objects.create(name="blocked", frequency="once", due=now,
            selection={"keys":["external"]})
        planning.tick(now - timedelta(seconds=2), now)
        rule.refresh_from_db()
        self.assertFalse(rule.enabled)
        self.assertFalse(Campaign.objects.exists())
        self.assertIn("bloquée", rule.status)
