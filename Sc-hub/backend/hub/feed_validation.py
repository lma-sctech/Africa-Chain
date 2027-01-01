"""Validate an administrator-provided sample without fetching or storing XML."""
from types import SimpleNamespace
from urllib.parse import urlsplit

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from lxml import etree
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .catalogue import SiteForm
from .feeds import feed_section, parse_feed
from .models import Site
from .pilot import scope, validate_items
from .qualification import excluded
from .services import Conflict, lock


class FeedSample(serializers.Serializer):
    id = serializers.IntegerField(min_value=1)
    updated = serializers.CharField(max_length=64)
    version = serializers.IntegerField(min_value=1)
    source_url = serializers.CharField(max_length=1100)
    xml = serializers.CharField(max_length=524288, trim_whitespace=False)
    confirmed = serializers.BooleanField()


class ValidateFeed(APIView):
    parser_classes = [JSONParser]

    @extend_schema(request=FeedSample, responses=SiteForm)
    @transaction.atomic
    def post(self, request):
        form = FeedSample(data=request.data)
        form.is_valid(raise_exception=True)
        data = form.validated_data
        if not data["confirmed"]:
            raise ValidationError("Confirmez la provenance et le droit d’utiliser cet échantillon.")
        lock()
        site = get_object_or_404(Site.objects.select_for_update(), pk=data["id"])
        q = site.qualification
        if (q.get("version") != data["version"]
                or SiteForm(site).data["updated"] != data["updated"]):
            raise Conflict("La fiche a changé. Rechargez le catalogue.")
        if (site.archived or q.get("rights") not in ("pending", "allowed")
                or excluded(site.url) or not site.url.startswith("https://")
                or site.excerpt or site.kind not in ("news", "press")):
            raise ValidationError("Cette fiche ne permet pas la validation du flux.")
        cfg = scope(site)
        try:
            feed = feed_section(cfg["sections"])
        except ValueError:
            feed = None
        if not feed or data["source_url"] != "https://" + urlsplit(site.url).netloc + feed["path"]:
            raise ValidationError("L’adresse doit correspondre exactement au flux enregistré.")
        try:
            items = parse_feed(data["xml"].encode("utf-8"), cfg)
            validate_items(SimpleNamespace(scope=cfg), items, 1)
        except (ValueError, OverflowError, etree.XMLSyntaxError, ValidationError) as error:
            messages = {
                "Invalid title or language": "Vérifiez les titres et les langues de la fiche.",
                "Invalid publication date": "Vérifiez les dates de publication.",
                "Invalid origin": "Un lien ne correspond pas au domaine HTTPS de la fiche.",
                "Outside feed scope": "Un lien sort de la rubrique des articles.",
                "Wrong format": "Le format ne correspond pas au flux enregistré.",
                "Invalid feed size": "Le flux dépasse 512 Kio.",
            }
            raise ValidationError(messages.get(str(error), "XML refusé. Vérifiez la structure et les métadonnées du flux.")) from None
        q["validated_version"] = q["version"]
        q["validation"] = {"at": timezone.now().isoformat(), "count": len(items),
                           "method": "offline_xml"}
        site.save(update_fields=["qualification", "updated"])
        return Response(SiteForm(site).data, headers={"Cache-Control": "no-store"})
