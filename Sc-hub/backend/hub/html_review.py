"""One transient HTML review at a time, independently of campaign permissions."""
import json
import os
from pathlib import Path
from threading import Timer
import uuid
from urllib.parse import urlsplit

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import PolymorphicProxySerializer, extend_schema
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .catalogue import SiteForm
from .extraction import article_in_scope, local_path
from .models import Site, Source, Campaign, Health, Research
from .privacy import recent, linked, state
from .qualification import Section, excluded
from .services import Conflict, lock, online

KEY = "html-review"
ERRORS = ("links", "title", "date", "language", "isolation", "analysis", "policy", "robots", "response", "refused")


class RequestBase(serializers.Serializer):
    id = serializers.IntegerField(min_value=1)
    updated = serializers.CharField(max_length=64)
    article = serializers.CharField(max_length=700)
    confirmed = serializers.BooleanField()


class URLRequest(RequestBase):
    mode = serializers.ChoiceField(choices=["url"])
    article = serializers.CharField(max_length=700, trim_whitespace=False)
    version = serializers.IntegerField(min_value=1)


class HTMLSample(RequestBase):
    listing = serializers.CharField(max_length=60000, trim_whitespace=False)
    detail = serializers.CharField(max_length=60000, trim_whitespace=False)


def eligible(site):
    q = site.qualification
    sections = q.get("sections", [])
    dossier = Research.objects.filter(site=site).first()
    if (site.archived or not site.url.startswith("https://") or excluded(site.url)
            or site.pages < 2 or site.kind not in ("news", "press") or site.excerpt
            or (dossier and (dossier.source_url != site.url or dossier.document.get("compatibility") == "Incompatible"
                             or dossier.document.get("rights", {}).get("Collecte automatisée") == "Interdit"))
            or q.get("rights") not in ("pending", "allowed") or not q.get("version")
            or len(sections) != 1 or sections[0].get("format", "html") != "html"
            or sections[0].get("excerpt") or sections[0].get("next_page")):
        raise ValidationError("Une seule rubrique HTML enregistrée, sans extrait ni pagination, deux pages minimum et un type unique sont requis. Vérifiez aussi les restrictions du dossier.")
    return sections[0]


def current_review():
    row = recent(KEY, 360)
    return row if row and row.signal.get("remote") else recent(KEY, 180)


def active():
    entry = current_review()
    if entry and entry.signal.get("state") in ("pending", "running"):
        if entry.signal["state"] == "pending" and not recent(KEY, 20):
            return False
        return True
    return False


def sample_file(ticket):
    return Path("/dev/shm") / ("schub-" + str(uuid.UUID(ticket)))


def forget(path):
    path.unlink(missing_ok=True)


def url_access(site):
    q = site.qualification
    if (q.get("rights") != "allowed" or not q.get("reviewed") or not q.get("evidence", "").strip()
            or site.pages < 3 or not 1 <= site.delay <= 45):
        raise ValidationError("Autorisation documentée, trois requêtes et délai de 1 à 45 secondes requis.")
    agent = recent("isolation", 30)
    if not (agent and agent.signal.get("url_capable") and state()["collection_allowed"]):
        raise Conflict("Vérifiez le lecteur et relancez le contrôle de sortie dans Infrastructure.")
    return agent.signal["reader_verified"]


def permit(entry, request):
    if not entry or not isinstance(request, dict):
        return {}
    job = entry.signal
    step = job.get("step", 0)
    if (not job.get("remote") or job["state"] != "running" or request.get("ticket") != job["ticket"]
            or step >= 3 or request.get("step") != step or Campaign.objects.exists()):
        return {}
    try:
        site = Site.objects.get(pk=job["site"])
        section = eligible(site)
        if site.updated.isoformat() != job["revision"] or url_access(site) != job["proof"]:
            return {}
    except (Conflict, ValidationError, Site.DoesNotExist):
        return {}
    job["step"] = step + 1
    entry.save(update_fields=["signal"])
    return {"url_permit": dict(ticket=job["ticket"], step=step, proof=job["proof"], url=site.url,
                               section=section, article=job["article"], delay=site.delay)}


def dispatch(data):
    """Called by authenticated v2 agent polls under the existing advisory lock."""
    result = data.get("html_result")
    if not data.get("html_capable") or data.get("version") != 2 or data.get("isolated") is not True:
        return {} if result is not None else None
    entry = current_review()
    if entry and entry.signal.get("feed"):
        from .feed_url import dispatch as dispatch_feed
        return dispatch_feed(entry, data)
    if not entry:
        Health.objects.filter(name=KEY).delete()
    if result is not None:
        if (not entry or entry.signal.get("state") != "running" or not isinstance(result, dict)
                or entry.signal["ticket"] != result.get("ticket")):
            return {}
        job = entry.signal
        job.pop("article", None)
        job.pop("proof", None)
        job.update(state="failed", error="analysis")
        if result.get("error") in ERRORS:
            job["error"] = result["error"]
        elif linked() and isinstance(result.get("plan"), dict) and (not job.get("remote") or job.get("step") == 3):
            plan = result["plan"]
            form = Section(data={"name":"review", "path":"/", **{k:plan.get(k) for k in ("title","date","links")}})
            if (plan.get("replayed") is True and form.is_valid() and all(form.validated_data[k] for k in ("title","date","links"))
                    and type(plan.get("count")) is int and 1 <= plan["count"] <= 256
                    and type(plan.get("candidates")) is int and 1 <= plan["candidates"] <= 8
                    and plan.get("language") in ("ar","fr","en")):
                job.update(state="done", plan={k:plan[k] for k in ("title","date","links","language","count","candidates")})
                job.pop("error")
        entry.save(update_fields=["signal"])
        return {}
    if data.get("html_busy"):
        return permit(entry, data.get("html_step"))
    if not entry or entry.signal["state"] != "pending" or not recent(KEY, 20):
        return None
    job = entry.signal
    path = sample_file(job["ticket"])
    try:
        if not linked() or Campaign.objects.exists():
            return {}
        site = Site.objects.get(pk=job["site"])
        if site.updated.isoformat() != job["revision"]:
            return {}
        eligible(site)
        if job.get("remote") and url_access(site) != job["proof"]:
            return {}
        payload = json.loads(path.read_bytes())
        job["state"] = "running"
        return {"html_review": payload}
    except (OSError, ValueError, Conflict, ValidationError, Site.DoesNotExist):
        return {}
    finally:
        forget(path)
        if job["state"] == "pending":
            job.update(state="failed", error="stale")
        entry.save(update_fields=["signal"])


def lookup(request, ticket):
    entry = current_review()
    if not entry or entry.signal.get("feed") or entry.signal["ticket"] != str(ticket) or request.user.pk != entry.signal["owner"]:
        raise Conflict("Analyse expirée. Relancez le contrôle.")
    return entry


class ReviewTicket(serializers.Serializer):
    ticket = serializers.UUIDField()


class ReviewStatus(serializers.Serializer):
    state = serializers.CharField()
    error = serializers.CharField(required=False)
    plan = serializers.DictField(required=False)


class ReviewConfirmation(serializers.Serializer):
    confirmed = serializers.BooleanField()


class ReviewHTML(APIView):
    @extend_schema(
        operation_id="start_html_review",
        request=PolymorphicProxySerializer(
            component_name="HTMLReviewRequest",
            serializers=[HTMLSample, URLRequest],
            resource_type_field_name=None,
        ),
        responses={202: ReviewTicket},
    )
    @transaction.atomic
    def post(self, request):
        if not isinstance(request.data, dict):
            raise ValidationError("Format invalide.")
        remote = request.data.get("mode") == "url"
        form = (URLRequest if remote else HTMLSample)(data=request.data)
        form.is_valid(raise_exception=True)
        args = form.validated_data
        lock()
        site = get_object_or_404(Site, pk=args["id"])
        if args["updated"] != SiteForm(site).data["updated"]:
            raise Conflict("Fiche modifiée. Rechargez le catalogue.")
        section = eligible(site)
        target = args["article"]
        extra = {}
        if remote:
            if args["version"] != site.qualification["version"] or not args["confirmed"]:
                raise ValidationError("Confirmez la version et le droit de lecture par URL.")
            if "listing" in request.data or "detail" in request.data:
                raise ValidationError("Ne joignez aucun document en mode URL.")
            origin = "https://" + urlsplit(site.url).netloc
            if not target.startswith(origin + "/"):
                raise ValidationError("L’URL HTTPS doit rester sur le domaine exact de la fiche.")
            target = target[len(origin):]
            extra = dict(remote=True, article=target, proof=url_access(site))
        if (not args["confirmed"] or local_path(target, "/", None) != target
                or not article_in_scope(section, target)):
            raise ValidationError("Confirmez la provenance et indiquez un chemin d’article de cette rubrique.")
        agent = recent("isolation", 30)
        if not (online() and linked() and agent and agent.signal.get("html_capable") and agent.signal["isolated"]):
            raise Conflict("Agent HTML Ubuntu indisponible ou isolation non confirmée.")
        if active() or Campaign.objects.exists() or recent("check", 35):
            raise Conflict("Une opération est en cours. Réessayez après sa clôture.")
        ticket = str(uuid.uuid4())
        path = sample_file(ticket)
        payload = dict(ticket=ticket, url=site.url, languages=site.languages, kind=site.kind, section=section,
                       article=target)
        if remote:
            payload.update(remote=True, delay=site.delay)
        else:
            payload.update(listing=args["listing"], detail=args["detail"])
        try:
            with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as handle:
                handle.write(json.dumps(payload, ensure_ascii=False).encode())
            timer = Timer(20, forget, args=(path,))
            timer.daemon = True
            timer.start()
            Health.objects.update_or_create(name=KEY, defaults=dict(seen=timezone.now(), signal=dict(
                state="pending", ticket=ticket, owner=request.user.pk, site=site.pk, revision=site.updated.isoformat(), **extra)))
        except Exception:
            forget(path)
            raise
        return Response({"ticket": ticket}, status=202)


class ReviewDecision(APIView):
    @extend_schema(operation_id="get_html_review", responses=ReviewStatus)
    def get(self, request, ticket):
        job = lookup(request, ticket).signal
        if job["state"] == "pending" and not recent(KEY, 20):
            raise Conflict("L’agent n’a pas reçu les documents à temps.")
        return Response({k:job[k] for k in ("state", "plan", "error") if k in job},
                        headers={"Cache-Control":"no-store"})

    @extend_schema(operation_id="confirm_html_review", request=ReviewConfirmation, responses=SiteForm)
    @transaction.atomic
    def post(self, request, ticket):
        lock()
        entry = lookup(request, ticket)
        job = entry.signal
        if (job["state"] != "done" or request.data.get("confirmed") is not True
                or Campaign.objects.exists()):
            raise Conflict("Proposition non disponible ou non confirmée.")
        site = get_object_or_404(Site.objects.select_for_update(), pk=job["site"])
        if site.updated.isoformat() != job["revision"]:
            raise Conflict("La fiche a changé. Relancez la vérification.")
        section = eligible(site)
        plan = job["plan"]
        if plan["language"] not in site.languages:
            raise Conflict("Langue hors périmètre.")
        q = site.qualification
        selectors = {k:plan[k] for k in ("title","date","links")}
        if any(section.get(k) != v for k,v in selectors.items()):
            section.update(selectors)
            q["version"] += 1
            if q["rights"] == "allowed":
                q.update(rights="pending", evidence="", reviewed=None)
        q["validated_version"] = q["version"]
        q["validation"] = dict(method="html_url" if job.get("remote") else "html_offline", replayed=True, at=timezone.now().isoformat(),
                               count=plan["count"], language=plan["language"])
        site.save(update_fields=["qualification","updated"])
        Source.objects.filter(site=site).update(qualified=False)
        entry.delete()
        return Response(SiteForm(site).data, headers={"Cache-Control":"no-store"})
