"""Import the reviewed scope only, without creating sites or changing permissions."""
import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from hub.models import Research, Site
from hub.research import Dossier
from hub.services import lock


def seed():
    return json.loads(Path(__file__).resolve().parents[2].joinpath("research_data.json").read_text("utf-8"))


@transaction.atomic
def synchronize(rows, apply=False):
    lock()
    sites = {s.url: s for s in Site.objects.select_for_update().filter(archived=False)}
    seen = set()
    counts = dict(created=0, updated=0, unchanged=0)
    for row in rows:
        url = row["url"]
        if url not in sites or url in seen:
            raise CommandError(f"URL absente, archivée ou dupliquée : {url}")
        seen.add(url)
        obj = Research.objects.filter(site=sites[url]).first()
        if obj and obj.source_url != url:
            raise CommandError(f"URL modifiée : {url}")
        form = Dossier(data=row["document"])
        if not form.is_valid():
            raise CommandError(f"{url} {form.errors}")
        data = dict(form.validated_data)
        if not obj:
            counts["created"] += 1
            if apply:
                Research.objects.create(site=sites[url], source_url=url, document=data)
            continue
        for key in obj.edited:
            data[key] = obj.document[key]
        if data == obj.document:
            counts["unchanged"] += 1
            continue
        counts["updated"] += 1
        if apply:
            obj.document = data
            obj.revision += 1
            obj.review, obj.reviewed = "pending", None
            obj.save()
    return counts


class Command(BaseCommand):
    help = "Simulation par défaut. Préserve les corrections manuelles par section."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true")

    def handle(self, *args, **options):
        rows = seed()
        if not isinstance(rows, list) or not rows:
            raise CommandError("Lot de dossiers vide ou incorrect.")
        result = synchronize(rows, options["apply"])
        self.stdout.write(("Import " if options["apply"] else "Simulation ") + str(result))
