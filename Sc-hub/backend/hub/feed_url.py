"""Manual validation of the saved feed by the isolated reader. No XML crosses the bridge."""
import uuid
from urllib.parse import urlsplit

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .catalogue import SiteForm
from .feeds import feed_section, MAX_ITEMS
from .html_review import KEY, ReviewTicket, active, current_review
from .models import Site, Health, Campaign, Research
from .privacy import recent, state
from .qualification import excluded
from .services import Conflict, lock

ERRORS = {"policy", "robots", "refused", "response", "format", "links", "metadata", "xml", "isolation"}


class FeedRequest(serializers.Serializer):
    id = serializers.IntegerField(min_value=1)
    updated = serializers.CharField(max_length=64)
    version = serializers.IntegerField(min_value=1)
    source_url = serializers.CharField(max_length=1100, trim_whitespace=False)
    confirmed = serializers.BooleanField()


def allowed(site):
    q = site.qualification
    dossier = Research.objects.filter(site=site).first()
    if (site.archived or not site.url.startswith("https://") or excluded(site.url)
            or q.get("rights") != "allowed" or not q.get("reviewed") or not q.get("evidence","").strip()
            or site.excerpt or site.kind not in ("news","press") or site.pages < 1
            or (dossier and (dossier.source_url != site.url
                or dossier.document.get("compatibility") == "Incompatible"
                or dossier.document.get("rights",{}).get("Collecte automatisée") == "Interdit"))):
        raise ValidationError("Une autorisation documentée et une fiche de flux compatible sont requises.")
    try:
        section = feed_section(q.get("sections", []))
    except ValueError:
        section = None
    if not section or section["path"] == "/robots.txt" or not section["path"].isascii():
        raise ValidationError("Vérifiez le chemin enregistré du flux RSS ou Atom.")
    if not 1 <= site.delay <= 45:
        raise ValidationError("Délai incompatible avec le contrôle en ligne. Utilisez un fichier autorisé.")
    return section


def proof():
    agent = recent("isolation", 30)
    if not (agent and agent.signal.get("feed_url") and state()["collection_allowed"]):
        raise Conflict("Contrôlez la sortie réseau dans Infrastructure et vérifiez le lecteur Ubuntu.")
    return agent.signal["reader_verified"]


class StartFeedURL(APIView):
    parser_classes = [JSONParser]

    @extend_schema(operation_id="start_feed_review", request=FeedRequest, responses={202: ReviewTicket})
    @transaction.atomic
    def post(self, request):
        form = FeedRequest(data=request.data)
        form.is_valid(raise_exception=True)
        data = form.validated_data
        if set(request.data) != set(data) or not data["confirmed"]:
            raise ValidationError("Confirmez le contrôle du flux enregistré, sans fichier joint.")
        lock()
        site = get_object_or_404(Site, pk=data["id"])
        if (site.qualification.get("version") != data["version"]
                or SiteForm(site).data["updated"] != data["updated"]):
            raise Conflict("Fiche modifiée. Rechargez le catalogue.")
        section = allowed(site)
        if data["source_url"] != "https://" + urlsplit(site.url).netloc + section["path"]:
            raise ValidationError("Adresse différente du flux enregistré.")
        if active() or Campaign.objects.exists() or recent("check",35):
            raise Conflict("Une opération est en cours.")
        ticket = str(uuid.uuid4())
        job = dict(ticket=ticket, owner=request.user.pk, site=site.pk, revision=site.updated.isoformat(),
                   state="pending", feed=True, step=0, proof=proof())
        Health.objects.update_or_create(name=KEY, defaults=dict(seen=timezone.now(),signal=job))
        return Response({"ticket":ticket},status=202,headers={"Cache-Control":"no-store"})


class FeedReviewStatus(serializers.Serializer):
    state = serializers.CharField()
    step = serializers.IntegerField(required=False)
    error = serializers.CharField(required=False)
    site = SiteForm(required=False)


class FeedURLStatus(APIView):
    @extend_schema(operation_id="get_feed_review", responses=FeedReviewStatus)
    def get(self, request, ticket):
        entry = current_review()
        job = entry.signal if entry else {}
        if (not job.get("feed") or job["ticket"] != str(ticket) or job["owner"] != request.user.pk
                or (job["state"] == "pending" and not recent(KEY,20))):
            raise Conflict("Contrôle expiré. Rechargez la fiche.")
        result = {k:job[k] for k in ("state","error","step") if k in job}
        if job["state"] == "done":
            result["site"] = SiteForm(get_object_or_404(Site,pk=job["site"])).data
        return Response(result, headers={"Cache-Control":"no-store"})


def dispatch(entry, data):
    """Only called under the shared campaign lock on authenticated isolated claims."""
    job = entry.signal
    if job["state"] not in ("pending","running"):
        return {} if data.get("html_busy") or "html_result" in data else None
    result = data.get("html_result")
    step = data.get("html_step")

    def finish(error=None):
        job.update(state="failed" if error else "done")
        job.pop("proof", None)
        if error:
            job["error"] = error
        entry.save(update_fields=["signal"])
        return {}

    if result is not None or step is not None:
        msg = result if result is not None else step
        if job["state"] != "running" or not isinstance(msg,dict) or msg.get("ticket") != job["ticket"]:
            return {}
        if result is not None and "error" in result:
            if not isinstance(result["error"], str) or result["error"] not in ERRORS:
                return finish("xml")
            return finish(result["error"])
    elif job["state"] == "running" or data.get("html_busy"):
        return {}
    if job["state"] == "pending" and not recent(KEY,20):
        return finish("policy")
    try:
        site = Site.objects.select_for_update().get(pk=job["site"])
        section = allowed(site)
        if site.updated.isoformat() != job["revision"] or Campaign.objects.exists() or proof() != job["proof"]:
            return finish("policy")
    except (Site.DoesNotExist, ValidationError, Conflict):
        return finish("policy")
    if result is not None:
        count = result.get("feed_count")
        if job["step"] != 2 or type(count) is not int or not 1 <= count <= MAX_ITEMS:
            return finish("xml")
        q = site.qualification
        q.update(validated_version=q["version"],validation=dict(method="url_xml",count=count,
                 at=timezone.now().isoformat()))
        site.save(update_fields=["qualification","updated"])
        return finish()
    if step is not None:
        index = job["step"]
        if index >= 2 or type(step.get("step")) is not int or step["step"] != index:
            return {}
        job["step"] += 1
        entry.save(update_fields=["signal"])
        return {"url_permit":dict(ticket=job["ticket"], step=index, proof=job["proof"],
                 url=site.url, section=section, article=None, delay=site.delay, feed=True)}
    job["state"] = "running"
    entry.save(update_fields=["signal"])
    return {"html_review":dict(ticket=job["ticket"], remote=True, feed=True, delay=site.delay,
            url=site.url, sections=[section], kind=site.kind, languages=site.languages, excerpt=False)}
