"""Manual, internal RSS reading only. No network, job or source authorization."""
import base64
import hashlib
import json
import sys
from datetime import date
from types import SimpleNamespace

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from rest_framework.exceptions import ValidationError

from hub.models import Campaign, Site, Source
from hub.pilot import scope, validate_items
from hub.services import lock, store_publications

ORIGIN = "https://www.wto.org/"
PATH = "/library/rss/latest_news_f.xml"


class Command(BaseCommand):
    help = "Import manuel des seules métadonnées du flux français de l’OMC depuis stdin."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true")
        parser.add_argument("--check-replay", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            body, digest = sys.stdin.read(65537).split()
            if len(body) > 60000:
                raise ValueError
            raw = base64.b64decode(body, validate=True)
            if hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError
            payload = json.loads(raw)
            if (not isinstance(payload, dict) or set(payload) != {"url", "items"}
                    or payload["url"] != ORIGIN.rstrip("/") + PATH):
                raise ValueError
        except (ValueError, UnicodeError, RecursionError):
            raise CommandError("Enveloppe RSS absente ou incorrecte.") from None
        lock()
        site = Site.objects.select_for_update().filter(url=ORIGIN, archived=False).first()
        if not site or Campaign.objects.exists():
            raise CommandError("Fiche absente ou campagne ouverte.")
        cfg = scope(site)
        sections = cfg["sections"]
        if (site.qualification.get("rights") == "denied" or site.excerpt or site.kind != "news"
                or site.languages != ["fr"] or len(sections) != 1
                or sections[0].get("format") != "rss" or sections[0].get("path") != PATH
                or not sections[0].get("article_root", "").startswith("/french/news_f/")):
            raise CommandError("Périmètre OMC non conforme.")
        items = payload["items"]
        try:
            validate_items(SimpleNamespace(scope=cfg), items, 1)
            for item in items:
                if (set(item) != {"title", "url", "published", "language", "kind", "excerpt"}
                        or item["excerpt"] or not 0 < len(item["title"].strip()) <= 240
                        or any(ch in item["title"] for ch in "<>\x00\r\n")
                        or date.fromisoformat(item["published"]).isoformat() != item["published"]):
                    raise ValueError
        except (ValidationError, ValueError, KeyError):
            raise CommandError("Métadonnées hors périmètre. Aucun import.") from None
        if not options["apply"]:
            return f"{len(items)} notices compatibles, aucune écriture."
        source, _ = Source.objects.get_or_create(site=site, defaults={
            "key": f"s{site.pk}", "group": site.group, "status": "Lecture RSS manuelle",
            "attribution": "nouvelles de l’OMC"
        })
        counts = store_publications(source, items, 1)
        if options["check_replay"]:
            sid = transaction.savepoint()
            replay = store_publications(source, items, 1)
            transaction.savepoint_rollback(sid)
            if replay["same"] != len(items):
                raise CommandError("Relecture incohérente. Annulation.")
            self.stdout.write(f"Relecture sans changement : {replay['same']}")
        return json.dumps(counts)
