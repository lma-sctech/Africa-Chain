from urllib.parse import urlsplit, urlunsplit
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError as InvalidURL
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, extend_schema_field
from .models import Site
from .qualification import blockers, revise
from .services import lock, Conflict
from .research import Summary, summary


class SiteForm(serializers.ModelSerializer):
    research = serializers.SerializerMethodField()

    @extend_schema_field(Summary(allow_null=True))
    def get_research(self, site):
        return summary(site)

    blockers = serializers.SerializerMethodField()
    url = serializers.CharField(max_length=700)
    pages = serializers.IntegerField(min_value=1, max_value=500)
    delay = serializers.IntegerField(min_value=1, max_value=86400)
    languages = serializers.ListField(
        child=serializers.ChoiceField(choices=["fr", "ar", "en"]),
        allow_empty=False,
        max_length=3,
    )

    class Meta:
        model = Site
        fields = "__all__"
        read_only_fields = ["updated", "id", "qualification"]

    def get_blockers(self, site) -> list[str]:
        from . import pilot, privacy
        if "transport" not in self.context:
            self.context["transport"] = privacy.state()
        status = self.context["transport"]
        reasons = blockers(site, network_ready=pilot.policy_ready(status))
        if (not site.archived and status.get("transport_mode") == "feeds"
                and not any(s.get("format") in ("rss", "atom") for s in site.qualification.get("sections", []))):
            reasons.append("feed_required")
        return reasons

    def validate_url(self, value):
        try:
            parts = urlsplit(value)
            host = (parts.hostname or "").lower().rstrip(".").encode("idna").decode()
            if (
                parts.scheme not in ("http", "https")
                or parts.username is not None
                or parts.port not in (None, 443 if parts.scheme == "https" else 80)
                or parts.query
                or parts.fragment
                or "\\" in value
                or host.endswith(
                    (".internal", ".local", ".localhost", ".lan", ".home", ".arpa")
                )
                or "." not in host
                or not host.split(".")[-1].isalpha()
            ):
                raise ValueError()
            result = urlunsplit((parts.scheme, host, parts.path or "/", "", ""))
            URLValidator(schemes=["http", "https"])(result)
            if len(result) > 700:
                raise ValueError()
        except (ValueError, InvalidURL, UnicodeError):
            raise serializers.ValidationError(
                "Indiquez une URL HTTP(S) publique, sans identifiants, paramètres ni fragment."
            )
        sites = Site.objects.filter(url=result)
        if self.instance:
            sites = sites.exclude(pk=self.instance.pk)
        if sites.exists():
            raise serializers.ValidationError("Cette URL est déjà enregistrée.")
        return result

    def validate_languages(self, values):
        return sorted(set(values))


class Catalogue(APIView):
    @extend_schema(responses=SiteForm(many=True))
    def get(self, request):
        return Response(
            SiteForm(Site.objects.select_related("research").order_by("-updated"), many=True).data,
            headers={"Cache-Control": "private, no-store"},
        )

    @extend_schema(request=SiteForm, responses=SiteForm)
    @transaction.atomic
    def post(self, request):
        lock()
        obj = None
        if "id" in request.data:
            if type(request.data["id"]) is not int:
                raise serializers.ValidationError("Identifiant invalide")
            obj = get_object_or_404(Site, pk=request.data["id"])
            if request.data.get("updated") != SiteForm(obj).data["updated"]:
                raise Conflict("La fiche a été modifiée. Rechargez le catalogue.")
        form = SiteForm(obj, data=request.data)
        form.is_valid(raise_exception=True)
        saved = form.save(qualification=revise(obj, form.validated_data))
        from .models import Source
        Source.objects.filter(site=saved).update(qualified=False)
        return Response(form.data, status=200 if obj else 201)
