"""Legacy lifecycle scenarios, excluded from runtime images."""
from unittest.mock import patch
from rest_framework.exceptions import ValidationError
from .models import Campaign, Source, Job
from . import services


def selected(selection):
    sources = Source.objects.filter(authorized=True)
    if "group" in selection:
        return sources.filter(group=selection["group"])
    return sources.filter(key__in=selection["keys"])


def launch(selection, key, scheduled=False):
    existing = Campaign.objects.first()
    if existing:
        if str(existing.key) == key:
            return existing
        raise services.Conflict("Campagne ouverte")
    if not services.online():
        raise services.Conflict("Agent absent")
    campaign = Campaign.objects.create(key=key, scheduled=scheduled)
    for source in selected(selection):
        Job.objects.create(source=source, campaign=campaign, scope={"test": True})
    return campaign


def validate(job, items, pages):
    if not isinstance(items, list) or len(items) != 2 or any(
        item.get("language") != job.source.key for item in items
    ):
        raise ValidationError("Lot invalide")


def isolate(case):
    for path, value in [
        ("hub.pilot.current", lambda job: job.scope == {"test": True}),
        ("hub.pilot.validate_items", validate),
    ]:
        fixture = patch(path, value)
        fixture.start()
        case.addCleanup(fixture.stop)


def execute(action, data):
    return services.execute(action, dict(data, version=2, isolated=True, pages=3))
