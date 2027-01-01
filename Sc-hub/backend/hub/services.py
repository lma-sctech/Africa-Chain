import datetime as dt
import hashlib
import json
import uuid

from django.db import transaction, connection
from django.utils import timezone as tz
from rest_framework.exceptions import APIException, ValidationError

from .models import Agent, Campaign, Job, Publication, Source, Site

LEASE = dt.timedelta(seconds=45)
REVIEW = dt.timedelta(minutes=15)


class Conflict(APIException):
    status_code = 409


def lock():
    # Serialise les décisions courtes du pilote, jamais les requêtes de collecte.
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(734813)")


def online():
    now = tz.now()
    return Agent.objects.filter(
        pk=1, seen__gt=now - dt.timedelta(seconds=30), seen__lte=now
    ).exists()


@transaction.atomic
def launch(selection, key):
    lock()
    current = Campaign.objects.first()
    if current:
        if str(current.key) == key:
            return current
        raise Conflict("Une campagne est encore ouverte")
    from . import pilot, html_review
    if html_review.active():
        raise Conflict("Validation de source en cours")
    if not isinstance(selection, dict) or set(selection) not in ({"ids","revisions"}, {"ids","revisions","period"}):
        raise ValidationError("Prévisualisation manuelle requise")
    check = pilot.preview({k:v for k,v in selection.items() if k != "revisions"})
    if not check["ready"] or selection["revisions"] != check["revisions"] or not online():
        raise Conflict("Sélection bloquée ou modifiée. Actualisez le contrôle.")
    campaign = Campaign.objects.create(key=key)
    for site in Site.objects.select_for_update().filter(pk__in=check["ids"]).order_by("pk"):
        source, _ = Source.objects.get_or_create(site=site, defaults={"key": f"s{site.pk}", "group": site.group})
        Job.objects.create(campaign=campaign, source=source, scope=pilot.scope(site, check.get("period")))
    return campaign


def complete(job, reason=""):
    job.reason = reason
    job.state = "failed" if reason else "done"
    job.token = job.expires = None
    job.save()
    source = job.source
    source.updated = tz.now()
    source.status = reason or "Collecte réussie"
    if not reason:
        source.qualified = True
    source.save()
    c = job.campaign
    if not c.jobs.filter(state__in=["waiting", "running"]).exists():
        if c.stopping:
            c.delete()
        else:
            c.review = tz.now()
            c.save()


def sweep():
    for job in Job.objects.filter(state="running", expires__lt=tz.now()):
        complete(job, "Liaison perdue")
    Campaign.objects.filter(scheduled=True, review__lte=tz.now() - REVIEW).delete()


def control(c, action):
    if action == "cancel":
        c.stopping = True
        c.jobs.filter(state="waiting").delete()
        if c.jobs.filter(state="running").exists():
            c.save()
        else:
            c.delete()
    elif not c.review:
        raise Conflict("Traitement en cours")
    elif action == "close":
        c.delete()
    elif action == "retry" and c.jobs.filter(state="failed").exists():
        c.jobs.filter(state="failed").update(state="waiting", reason="")
        c.review = None
        c.save()
    else:
        raise Conflict("Action indisponible")


def receive(job, data):
    items = data.get("items")
    from .pilot import validate_items
    if not job.scope:
        raise ValidationError("Périmètre manquant")
    pages = data.get("pages")
    validate_items(job, items, pages)
    coverage = {}
    if job.scope.get("period"):
        coverage = data.get("coverage")
        if (not isinstance(coverage, dict) or set(coverage) != {"scanned","matched","starts_late"}
                or not all(type(n) is int for n in coverage.values())
                or not 1 <= coverage["scanned"] <= 500
                or not 0 <= coverage["matched"] <= coverage["scanned"]
                or coverage["starts_late"] not in (0,1)):
            raise ValidationError("Couverture du flux invalide")
        from .feeds import MAX_ITEMS
        if len(items) != min(MAX_ITEMS, coverage["matched"]):
            raise ValidationError("Décompte du flux incohérent")
    digest = hashlib.sha256(json.dumps([items, coverage] if coverage else items, sort_keys=True).encode()).hexdigest()
    if job.digest:
        if digest != job.digest:
            raise Conflict("Lot différent")
        return
    job.counts = store_publications(job.source, items, pages)
    job.counts.update(coverage)
    job.digest = digest
    job.save()


@transaction.atomic
def store_publications(source, items, pages):
    required = {"title", "url", "language", "published", "excerpt", "kind"}
    expected = {item["url"] for item in items}
    counts = dict(new=0, changed=0, same=0, pages=pages)
    for item in items:
        if (
            not isinstance(item, dict)
            or set(item) != required
            or not all(isinstance(v, str) for v in item.values())
            or item["url"] not in expected
            or not 0 < len(item["title"].strip()) <= 240
            or len(item["excerpt"]) > 300
            or item["kind"] not in ("actualité", "communiqué")
        ):
            raise ValidationError("Fiche invalide")
        item = item.copy()
        expected.remove(item["url"])
        try:
            item["published"] = dt.date.fromisoformat(item["published"])
        except ValueError:
            raise ValidationError("Date incorrecte")
        existing = Publication.objects.filter(
            source=source, url=item["url"]
        ).first()
        now = tz.now()
        if existing is None:
            Publication.objects.create(source=source, seen=now, changed=now, **item)
            counts["new"] += 1
        elif any(getattr(existing, k) != v for k, v in item.items()):
            Publication.objects.filter(pk=existing.pk).update(
                seen=now, changed=now, **item
            )
            counts["changed"] += 1
        else:
            existing.seen = now
            existing.save(update_fields=["seen"])
            counts["same"] += 1
    return counts


@transaction.atomic
def execute(action, data):
    from .privacy import control, invalidate
    lock()
    sweep()
    if not online():
        invalidate(reset_isolation=True)
    Agent.objects.update_or_create(pk=1, defaults={"seen": tz.now()})
    reply = control(action, data)
    if reply is not None:
        return reply
    if action == "claim":
        from .html_review import dispatch
        review = dispatch(data)
        if review is not None:
            return review
        if Job.objects.filter(state="running").exists():
            return {}
        job = Job.objects.filter(state="waiting", campaign__stopping=False).first()
        if not job:
            return {}
        if job.scope:
            from .pilot import current
            if data.get("version") != 2 or data.get("isolated") is not True or not current(job):
                complete(job, "Contrôle du périmètre refusé")
                return {}
        else:
            complete(job, "Collecte externe bloquée")
            return {}
        job.token = uuid.uuid4()
        job.state = "running"
        job.expires = tz.now() + LEASE
        job.attempts += 1
        job.save()
        return dict(
            **({"version": 2, "scope": job.scope} if job.scope else {}),
            token=str(job.token),
            source=job.source.key,
            discover=not job.source.qualified,
            delivered=bool(job.digest),
            job=job.pk,
            campaign=str(job.campaign_id),
        )
    try:
        token = uuid.UUID(str(data.get("token")))
    except ValueError:
        raise Conflict("Jeton absent")
    job = Job.objects.filter(token=token, state="running").first()
    if not job:
        raise Conflict("Tentative expirée")
    if job.scope:
        from .pilot import current
        if data.get("version") != 2 or not current(job):
            complete(job, "Autorisation suspendue")
            return {"stop": True}
    if job.campaign.stopping:
        complete(job, "Arrêt demandé")
        return {"stop": True}
    if action == "heartbeat":
        job.expires = tz.now() + LEASE
        job.save()
    elif action == "batch":
        receive(job, data)
    elif action == "finish":
        reason = data.get("error", "")
        if reason not in (
            "",
            "Extraction invalide",
            "Analyse impossible",
            "Collecte interrompue",
        ):
            raise ValidationError("Motif invalide")
        if not reason and not job.digest:
            raise Conflict("Lot manquant")
        complete(job, reason)
    return {"accepted": True}
