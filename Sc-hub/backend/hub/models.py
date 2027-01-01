import uuid
from django.db import models as m
from django.utils import timezone


class Source(m.Model):
    attribution = m.CharField(max_length=160, blank=True, default="")
    site = m.OneToOneField("Site", null=True, on_delete=m.PROTECT, related_name="execution")
    key = m.CharField(
        max_length=12, unique=True
    )
    group = m.CharField(max_length=40, default="Pilote")
    authorized = m.BooleanField(default=False)
    qualified = m.BooleanField(default=False)
    status = m.CharField(max_length=90, default="À découvrir")
    updated = m.DateTimeField(null=True)


class Campaign(m.Model):
    id = m.UUIDField(primary_key=True, default=uuid.uuid4)
    singleton = m.BooleanField(unique=True, default=True)
    key = m.UUIDField(unique=True)
    scheduled = m.BooleanField(default=False)
    created = m.DateTimeField(auto_now_add=True)
    review = m.DateTimeField(null=True)
    stopping = m.BooleanField(default=False)


class Job(m.Model):
    scope = m.JSONField(default=dict, db_default={})
    campaign = m.ForeignKey(Campaign, on_delete=m.CASCADE, related_name="jobs")
    source = m.OneToOneField(Source, on_delete=m.PROTECT)
    state = m.CharField(max_length=20, default="waiting")
    token = m.UUIDField(null=True, unique=True)
    expires = m.DateTimeField(null=True)
    attempts = m.PositiveIntegerField(default=0)
    digest = m.CharField(max_length=64, blank=True)
    counts = m.JSONField(default=dict)
    reason = m.CharField(max_length=60, blank=True)


class Publication(m.Model):
    source = m.ForeignKey(Source, on_delete=m.PROTECT)
    url = m.URLField(max_length=700)
    title = m.CharField(max_length=240)
    language = m.CharField(max_length=2)
    published = m.DateField()
    excerpt = m.CharField(max_length=300, blank=True)
    kind = m.CharField(max_length=30)
    seen = m.DateTimeField()
    changed = m.DateTimeField()

    class Meta:
        constraints = [m.UniqueConstraint(fields=["source", "url"], name="source_url")]


class Reading(m.Model):
    user = m.ForeignKey("auth.User", on_delete=m.CASCADE)
    publication = m.ForeignKey(Publication, on_delete=m.CASCADE)
    read = m.BooleanField(default=False)
    favorite = m.BooleanField(default=False)

    class Meta:
        constraints = [m.UniqueConstraint(fields=["user", "publication"], name="user_publication")]


class Schedule(m.Model):
    name = m.CharField(max_length=80)
    selection = m.JSONField()
    frequency = m.CharField(max_length=12)
    due = m.DateTimeField(null=True)
    enabled = m.BooleanField(default=True)
    status = m.CharField(max_length=80, default="Planifiée")


class Agent(m.Model):
    seen = m.DateTimeField(default=timezone.now)


class Health(m.Model):
    name = m.CharField(primary_key=True, max_length=12)
    seen = m.DateTimeField(default=timezone.now)
    signal = m.JSONField(default=dict)


class Site(m.Model):
    name = m.CharField(max_length=100)
    url = m.URLField(max_length=700, unique=True)
    publisher = m.CharField(max_length=120, blank=True)
    group = m.CharField(max_length=40)
    languages = m.JSONField()
    kind = m.CharField(
        max_length=10, choices=[("news", "News"), ("press", "Press"), ("both", "Both")]
    )
    priority = m.CharField(
        max_length=8, choices=[("high", "High"), ("normal", "Normal"), ("low", "Low")]
    )
    pages = m.PositiveIntegerField()
    delay = m.PositiveIntegerField()
    notes = m.CharField(max_length=500, blank=True)
    excerpt = m.BooleanField(default=False)
    archived = m.BooleanField(default=False)
    qualification = m.JSONField(default=dict, db_default={}, blank=True)
    updated = m.DateTimeField(auto_now=True)


class Research(m.Model):
    """Current documentary assessment only. Never read by the execution policy."""
    site = m.OneToOneField(Site, on_delete=m.CASCADE, related_name="research")
    source_url = m.URLField(max_length=700)
    document = m.JSONField()
    edited = m.JSONField(default=list)
    revision = m.PositiveIntegerField(default=1)
    review = m.CharField(max_length=15, default="pending")
    reviewed = m.DateTimeField(null=True)
    comment = m.CharField(max_length=1000, blank=True)
