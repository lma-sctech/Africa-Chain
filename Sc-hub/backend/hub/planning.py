import datetime as dt

from django.db import transaction
from django.utils import timezone as tz
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError
from .models import Schedule
from .services import lock, sweep


def real_time(local):
    value = local.astimezone(dt.timezone.utc)
    return value if tz.localtime(value) == local else None


def advance(rule, now):
    if rule.frequency == "once":
        rule.enabled = False
        rule.due = None
        return
    local = tz.localtime(rule.due)
    while True:
        local += dt.timedelta(days=1 if rule.frequency == "daily" else 7)
        value = real_time(local)
        if value and value > now:
            rule.due = value
            break


def configure(data):
    if "id" in data:
        rule = get_object_or_404(Schedule, pk=data["id"])
        if data["action"] == "delete":
            rule.delete()
            return
        if data["action"] == "toggle" and rule.due:
            rule.enabled = not rule.enabled
            rule.status = "Planifiée" if rule.enabled else "Suspendue"
            if rule.enabled and rule.due <= tz.now():
                advance(rule, tz.now())
                rule.status = "Échéance passée"
            rule.save()
            return
        raise ValidationError("Règle inactive")
    raise ValidationError("Planification suspendue pendant le pilote")


@transaction.atomic
def tick(previous, now):
    lock()
    sweep()
    rules = list(
        Schedule.objects.select_for_update().filter(enabled=True, due__lte=now)
    )
    # Existing rules can expire, but the manual pilot must never dispatch them.
    for rule in rules:
        missed = previous is None or rule.due <= previous or now - previous > dt.timedelta(seconds=30)
        rule.status = "Échéance ignorée" if missed else "Collecte externe bloquée"
        advance(rule, now)
        rule.save()
