"""Only current, typed operational data. No network addresses or diagnostics text."""

from datetime import timedelta
from django.utils import timezone
from django.db import connection
from rest_framework import serializers
from rest_framework.response import Response
from .models import Health, Agent


class HostSignal(serializers.Serializer):
    vpn = serializers.ChoiceField(choices=["online", "offline", "unknown"])
    path = serializers.ChoiceField(choices=["direct", "relay", "unknown"])
    link = serializers.ChoiceField(
        choices=["waiting", "connecting", "connected", "blocked", "stopped"]
    )
    error = serializers.ChoiceField(
        choices=[
            "",
            "network",
            "identity",
            "auth",
            "port",
            "policy",
            "agent",
            "vpn",
            "config",
        ]
    )


class NodeSignal(serializers.Serializer):
    cpu = serializers.FloatField(min_value=0, max_value=100, allow_null=True)
    memory = serializers.IntegerField(min_value=0)
    disk = serializers.IntegerField(min_value=0)
    scrapy = serializers.BooleanField()
    ollama = serializers.BooleanField()
    qwen = serializers.ChoiceField(choices=["ready", "loaded", "missing", "unknown"])


def record(name, values=None):
    Health.objects.update_or_create(
        name=name, defaults={"signal": values or {}, "seen": timezone.now()}
    )


def ingest(kind, values):
    serializer = (HostSignal if kind == "host" else NodeSignal)(data=values)
    serializer.is_valid(raise_exception=True)
    record(kind, dict(serializer.validated_data))


def status():
    from .privacy import state
    now = timezone.now()
    data = {r.name: r for r in Health.objects.all()}

    def fresh(key):
        entry = data.get(key)
        if entry and entry.seen <= now and now - entry.seen < timedelta(seconds=35):
            return entry.signal
        return None

    agent = Agent.objects.filter(pk=1).first()
    alive = bool(agent and agent.seen <= now and now - agent.seen < timedelta(seconds=30))
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        database = cursor.fetchone() == (1,)
    return Response(
        {
            "checked_at": now,
            "node_received": data["node"].seen if alive and fresh("node") else None,
            "database": database,
            "privacy": state(),
            "clock": fresh("clock") is not None,
            "online": alive,
            "last_seen": agent.seen if agent else None,
            "host": fresh("host"),
            "node": fresh("node") if alive else None,
        }
    )
