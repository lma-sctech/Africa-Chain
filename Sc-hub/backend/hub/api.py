import secrets
import uuid

from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.middleware.csrf import get_token
from django.urls import path
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.cache import never_cache
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework.decorators import (
    api_view,
    permission_classes,
    authentication_classes,
)
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError
from drf_spectacular.utils import extend_schema

from .models import Campaign, Publication, Reading, Schedule, Site
from .pilot import LIMITS
from django.db.models import Exists, OuterRef
from . import services as svc
from . import monitor, privacy
from .planning import configure
from .catalogue import Catalogue
from .qualification import Qualification, Simulate
from .feed_validation import ValidateFeed
from .feed_url import StartFeedURL, FeedURLStatus
from .html_review import ReviewHTML, ReviewDecision
from . import research


def endpoint(methods, public=False):
    def wrap(fn):
        if public:
            fn = permission_classes([AllowAny])(fn)
            if fn.__name__ == "runner":
                fn = authentication_classes([])(fn)
        operation = fn.__name__ if len(methods) == 1 else None
        fn = api_view(methods)(fn)
        return never_cache(
            extend_schema(operation_id=operation, request=dict, responses=dict)(fn)
        )

    return wrap


@endpoint(["GET", "POST", "DELETE"], public=True)
@csrf_protect
def session(request):
    raw = request._request
    if request.method == "POST":
        user = authenticate(
            raw,
            username=request.data.get("username"),
            password=request.data.get("password"),
        )
        if not user or not user.is_staff:
            raise PermissionDenied("Connexion refusée")
        login(raw, user)
    if request.method == "DELETE":
        if raw.user.is_authenticated:
            logout(raw)
    return Response(
        {
            "user": raw.user.get_username() if raw.user.is_staff else "",
            "csrf": get_token(raw),
        }
    )


@endpoint(["GET"])
def dashboard(request):
    marks = Reading.objects.filter(user=request.user, publication_id=OuterRef("pk"))
    campaign = Campaign.objects.first()
    active = None
    if campaign:
        active = dict(
            id=campaign.pk,
            scheduled=campaign.scheduled,
            review=campaign.review,
            stopping=campaign.stopping,
            created=campaign.created,
            period=next((j.scope.get("period") for j in campaign.jobs.all()), None),
            jobs=list(
                campaign.jobs.values(
                    "source__key", "source__site__name", "source__site_id", "state", "reason", "counts", "attempts"
                )
            ),
        )
    return Response(
        dict(
            online=svc.online(),
            campaign=active,
            catalogue_count=Site.objects.filter(archived=False).count(),
            privacy=privacy.state(),
            limits=LIMITS,
            schedules=list(Schedule.objects.order_by("pk").values()),
            publications=list(
                Publication.objects.filter(source__site__isnull=False)
                .annotate(is_read=Exists(marks.filter(read=True)), favorite=Exists(marks.filter(favorite=True)))
                .order_by("-published", "pk").values("id", "is_read", "favorite", "source__attribution", "source__site__group", "source__site__name", "url", "title",
                    "seen", "changed", "excerpt", "kind", "language", "published")
            ),
        )
    )


@endpoint(["POST"])
@transaction.atomic
def reading(request):
    data = request.data
    if not isinstance(data, dict) or set(data) != {"ids", "field", "value"}:
        raise ValidationError("Modification incorrecte")
    ids, field, value = data["ids"], data["field"], data["value"]
    if (field not in ("read", "favorite") or type(value) is not bool
            or not isinstance(ids, list) or not 1 <= len(ids) <= 100
            or any(type(i) is not int or not 0 < i < 2**63 for i in ids)):
        raise ValidationError("Sélection incorrecte")
    rows = list(Publication.objects.select_for_update(of=("self",))
                .filter(pk__in=ids, source__site__isnull=False).order_by("pk"))
    if len(rows) != len(ids):
        raise ValidationError("Sélection périmée")
    for row in rows:
        mark, _ = Reading.objects.update_or_create(
            user=request.user, publication=row, defaults={field: value})
        if not mark.read and not mark.favorite:
            mark.delete()
    return Response({"updated": len(rows)})


@endpoint(["POST"])
def preview(request):
    from .pilot import preview as evaluate
    return Response(evaluate(request.data.get("selection")))


@endpoint(["POST"])
def campaigns(request):
    try:
        key = str(uuid.UUID(request.data.get("key", "")))
    except (ValueError, TypeError, AttributeError):
        raise ValidationError("Clé manquante")
    return Response(
        {"id": svc.launch(request.data.get("selection"), key).pk}, status=202
    )


@endpoint(["POST"])
@transaction.atomic
def change(request, pk, action):
    svc.lock()
    svc.control(get_object_or_404(Campaign, pk=pk), action)
    return Response({})


@endpoint(["POST"])
@transaction.atomic
def schedules(request):
    svc.lock()
    configure(request.data)
    return Response({})


@endpoint(["GET"])
def infrastructure(request):
    return monitor.status()


@endpoint(["POST"])
def verify_privacy(request):
    privacy.request_check()
    return Response({"state": "checking"}, status=202)


@endpoint(["POST"], public=True)
def runner(request, action):
    if not secrets.compare_digest(
        request.headers.get("Authorization", "").encode(),
        ("Bearer " + settings.RUNNER_TOKEN).encode(),
    ):
        raise PermissionDenied()
    if (
        action not in ("claim", "heartbeat", "batch", "finish", "status")
        or request.data.get("version") not in (1, 2)
    ):
        raise ValidationError("Contrat incorrect")
    if action == "status":
        with transaction.atomic():
            svc.lock()
            was_linked = privacy.linked()
            monitor.ingest("host", request.data)
            if not was_linked or not privacy.linked():
                privacy.invalidate()
        return Response({"online": svc.online()})
    if action in ("heartbeat", "claim") and "metrics" in request.data:
        monitor.ingest("node", request.data["metrics"])
    return Response(svc.execute(action, request.data))


urlpatterns = [
    path("api/v1/sources/research/summary", research.Overview.as_view()),
    path("api/v1/sources/<int:pk>/research", research.Detail.as_view()),
    path("api/v1/sources/<int:pk>/research/review", research.Review.as_view()),
    path("api/v1/infrastructure/status", infrastructure),
    path("api/v1/infrastructure/verify", verify_privacy),
    path("api/v1/sources/catalogue", Catalogue.as_view()),
    path("api/v1/sources/qualification", Qualification.as_view()),
    path("api/v1/sources/html-review", ReviewHTML.as_view()),
    path("api/v1/sources/html-review/<uuid:ticket>", ReviewDecision.as_view()),
    path("api/v1/sources/validate-feed", ValidateFeed.as_view()),
    path("api/v1/sources/feed-url", StartFeedURL.as_view()),
    path("api/v1/sources/feed-url/<uuid:ticket>", FeedURLStatus.as_view()),
    path("api/v1/sources/simulate", Simulate.as_view()),
    path("api/v1/session", session),
    path("api/v1/dashboard", dashboard),
    path("api/v1/publications/reading", reading),
    path("api/v1/campaigns", campaigns),
    path("api/v1/campaigns/preview", preview),
    path("api/v1/campaigns/<uuid:pk>/<str:action>", change),
    path("api/v1/schedules", schedules),
    path("api/v1/runner/<str:action>", runner),
]
