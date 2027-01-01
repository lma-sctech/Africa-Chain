import datetime as dt
import uuid
from django.test import TestCase
from django.utils import timezone as tz
from .models import Source, Campaign, Job, Schedule
from . import services
from .planning import tick, real_time


from .test_support import isolate, launch, execute


class ClockTests(TestCase):
    def setUp(self):
        isolate(self)
        self.now = tz.now()
        self.source = Source.objects.create(key="fr", authorized=True)
        self.selection = {"keys": ["fr"]}
        self.rule = Schedule.objects.create(
            name="Atlas", frequency="once", due=self.now, selection=self.selection
        )

    def start(self):
        tick(self.now - dt.timedelta(seconds=5), self.now)
        self.rule.refresh_from_db()
        self.assertFalse(self.rule.enabled)

    def test_offline(self):
        self.start()
        self.assertFalse(Campaign.objects.exists())

    def test_conflict(self):
        execute("claim", {})
        manual = launch(self.selection, str(uuid.uuid4()))
        self.start()
        self.assertEqual(Campaign.objects.get().pk, manual.pk)

    def test_no_dispatch_with_online_runner(self):
        execute("claim", {})
        self.start()
        self.assertEqual(self.rule.status, "Collecte externe bloquée")
        self.assertFalse(Campaign.objects.exists())

    def test_auto_close(self):
        execute("claim", {})
        campaign = launch(self.selection, str(uuid.uuid4()), scheduled=True)
        self.assertTrue(campaign.scheduled)
        j = execute("claim", {})
        execute("finish", dict(token=j["token"], error="Extraction invalide"))
        Campaign.objects.update(review=self.now - dt.timedelta(minutes=16))
        services.sweep()
        self.assertFalse(Job.objects.exists())
        self.assertFalse(Campaign.objects.exists())
        self.source.refresh_from_db()
        self.assertEqual(self.source.status, "Extraction invalide")

    def test_pause_after_sleep(self):
        execute("claim", {})
        tick(self.now - dt.timedelta(minutes=5), self.now)
        self.assertFalse(Campaign.objects.exists())

    def test_casablanca_gap_and_fold(self):
        zone = tz.get_current_timezone()
        # Find the actual transitions using the installed time-zone database.
        start = dt.datetime(2026, 1, 1, tzinfo=zone)
        jumps = []
        for i in range(366):
            day = start + dt.timedelta(days=i)
            diff = (day + dt.timedelta(days=1)).utcoffset() - day.utcoffset()
            if diff:
                jumps.append(diff)
                local = day.replace(hour=2, minute=30)
                if diff > dt.timedelta(0):
                    self.assertIsNone(real_time(local))
                else:
                    self.assertEqual(
                        real_time(local),
                        local.replace(fold=0).astimezone(dt.timezone.utc),
                    )
        self.assertIn(dt.timedelta(hours=1), jumps)
        self.assertIn(dt.timedelta(hours=-1), jumps)
