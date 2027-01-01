"""Prepare section-specific extraction plans without network calls or sample storage."""
import re
from urllib.parse import urlsplit

from cssselect import HTMLTranslator, SelectorError
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from lxml import etree
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from .extraction import extract
from .feeds import feed_section
from .models import Site
from .services import Conflict, lock

PLAN_FIELDS = ("links", "title", "date", "next_page", "excerpt")
SCOPE = ("url", "pages", "delay", "kind", "languages", "excerpt", "notes", "archived")


def excluded(url):
    host = urlsplit(url).hostname or ""
    return any(host == suffix or host.endswith("." + suffix) for suffix in ("gov.ma", "europa.eu"))


def blockers(site, *, network_ready=False) -> list[str]:
    if site.archived:
        return ["archived"]
    config = site.qualification or {}
    reasons = [] if network_ready else ["privacy"]
    rights = config.get("rights")
    sections = config.get("sections", [])
    try:
        feed = feed_section(sections)
    except ValueError:
        feed = None
        reasons.append("qualification")
    if feed and (site.kind not in ("news", "press") or site.excerpt):
        reasons.append("qualification")
    if rights != "allowed":
        reasons.append("denied" if rights == "denied" else "authorization")
    if rights == "allowed" and not (config.get("reviewed") and config.get("evidence")):
        reasons.append("authorization")
    if not (sections
            and (feed or all(all(row.get(k) for k in ("links", "title", "date")) for row in sections))
            and config.get("validated_version") == config.get("version") and config.get("version")):
        reasons.append("qualification")
    if not sections and urlsplit(site.url).path in ("", "/"):
        reasons.append("section")
    if excluded(site.url):
        reasons.append("excluded_domain")
    return list(dict.fromkeys(reasons))


def revise(site, data):
    if not site or not site.qualification:
        return {}
    changes = [key for key in SCOPE if key in data and data[key] != getattr(site, key)]
    if not changes:
        return site.qualification
    config = dict(site.qualification)
    if config["rights"] == "allowed":
        config.update(rights="pending", evidence="", reviewed=None)
    if "url" in changes:
        config.update(sections=[], rights="pending", evidence="", reviewed=None)
    if "excerpt" in changes:
        config["sections"] = [dict(row, excerpt="") for row in config["sections"]]
    config.pop("validated_version", None)
    config.pop("validation", None)
    config["version"] += 1
    return config


class Section(serializers.Serializer):
    format = serializers.ChoiceField(choices=["html", "rss", "atom"], required=False)
    article_root = serializers.CharField(max_length=400, required=False, allow_blank=True)
    name = serializers.CharField(max_length=80)
    path = serializers.CharField(max_length=400)
    links = serializers.CharField(max_length=160, allow_blank=True, default="")
    title = serializers.CharField(max_length=160, allow_blank=True, default="")
    date = serializers.CharField(max_length=160, allow_blank=True, default="")
    next_page = serializers.CharField(max_length=160, allow_blank=True, default="")
    excerpt = serializers.CharField(max_length=160, allow_blank=True, default="")

    def validate_article_root(self, value):
        if value and (value == "/" or not value.endswith("/")):
            raise serializers.ValidationError("Indiquez un sous-dossier terminé par /.")
        return self.validate_path(value) if value else value

    def validate_path(self, value):
        if (not re.fullmatch(r"/[\w./~-]*", value) or "//" in value
                or set(value.split("/")) & {".", ".."}):
            raise serializers.ValidationError("Utilisez un chemin relatif au domaine, par exemple /actualites/.")
        return value

    def validate(self, attrs):
        for field in PLAN_FIELDS:
            selector = attrs[field]
            if not selector:
                continue
            # Bounded subset shared by Scrapy and this offline evaluator.
            if not re.fullmatch(r"[\w.#> -]+", selector) or len(selector.replace(">", " ").split()) > 8:
                raise serializers.ValidationError({field: "Utilisez des balises, classes, identifiants et relations simples."})
            try:
                HTMLTranslator().css_to_xpath(selector)
            except SelectorError:
                raise serializers.ValidationError({field: "Sélecteur CSS invalide."})
        return attrs


class Review(serializers.Serializer):
    id = serializers.IntegerField(min_value=1)
    updated = serializers.CharField()
    rights = serializers.ChoiceField(choices=["pending", "allowed", "denied"])
    confirmed = serializers.BooleanField(default=False)
    evidence = serializers.CharField(max_length=500, allow_blank=True, default="")
    sections = Section(many=True, max_length=20)

    def validate(self, attrs):
        try:
            feed_section(attrs["sections"])
        except ValueError:
            raise serializers.ValidationError("Un seul flux sans sélecteurs et une rubrique d’articles telle que /actualites/ sont requis.")
        paths = [row["path"].rstrip("/") for row in attrs["sections"]]
        if len(paths) != len(set(paths)):
            raise serializers.ValidationError("Chaque rubrique doit avoir un chemin distinct.")
        if attrs["rights"] != "pending" and not attrs["evidence"]:
            raise serializers.ValidationError("Précisez la référence de la décision.")
        if attrs["rights"] == "allowed" and not paths:
            raise serializers.ValidationError("Indiquez au moins une rubrique couverte.")
        if attrs["rights"] == "allowed" and not attrs["confirmed"]:
            raise serializers.ValidationError("Confirmez les droits sur ces rubriques.")
        return attrs


class Qualification(APIView):
    @extend_schema(request=Review, responses=dict)
    @transaction.atomic
    def post(self, request):
        from .catalogue import SiteForm

        form = Review(data=request.data)
        form.is_valid(raise_exception=True)
        data = form.validated_data
        lock()
        site = get_object_or_404(Site, pk=data["id"])
        if site.archived or SiteForm(site).data["updated"] != data["updated"]:
            raise Conflict("La fiche a changé. Rechargez le catalogue.")
        if data["rights"] == "allowed" and (excluded(site.url) or not site.url.startswith("https://")):
            raise serializers.ValidationError("Domaine exclu ou HTTPS requis.")
        if not site.excerpt and any(row["excerpt"] for row in data["sections"]):
            raise serializers.ValidationError("Les extraits ne sont pas autorisés sur cette fiche.")
        old = site.qualification or {}
        if feed_section(data["sections"]) and (site.excerpt or site.kind == "both"):
            raise serializers.ValidationError("Choisissez un type unique et désactivez les extraits sur la fiche.")
        current = {key: data[key] for key in ("rights", "evidence", "sections")}
        if any(old.get(k) != v for k, v in current.items()):
            current["version"] = old.get("version", 0) + 1
            current["reviewed"] = timezone.now().isoformat() if data["rights"] != "pending" else None
            site.qualification = current
            site.save(update_fields=["qualification", "updated"])
            from .models import Source
            Source.objects.filter(site=site).update(qualified=False)
        return Response(SiteForm(site).data, headers={"Cache-Control": "no-store"})


class Sample(serializers.Serializer):
    site_id = serializers.IntegerField(min_value=1, required=False)
    section = Section()
    listing = serializers.CharField(max_length=60000)
    detail = serializers.CharField(max_length=60000)


class Simulate(APIView):
    @extend_schema(request=Sample, responses=dict)
    def post(self, request):
        form = Sample(data=request.data)
        form.is_valid(raise_exception=True)
        data = form.validated_data
        pk = data.pop("site_id", None)
        site = get_object_or_404(Site, pk=pk) if pk else None
        try:
            values, counts, errors = extract(
                **data, origin=site.url if site else None,
                allow_excerpt=bool(site and site.excerpt)
            )
        except (ValueError, etree.Error):
            raise serializers.ValidationError("Extrait HTML illisible.")
        summary = {"counts": counts, "matched": not errors}
        if site:
            summary.update(errors=errors, unique_links=len(values.get("links", [])))
        return Response(summary, headers={"Cache-Control": "no-store"})
