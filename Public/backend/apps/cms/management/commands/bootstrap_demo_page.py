from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from wagtail.models import Site

from apps.cms.models import StandardPage


class Command(BaseCommand):
    help = (
        "Create the published page used by the headless CMS proof of concept, "
        "without overwriting it if it already exists."
    )

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError(
                "Cette commande de démonstration est réservée aux environnements de développement."
            )

        try:
            root_page = Site.objects.get(is_default_site=True).root_page
        except Site.DoesNotExist as error:
            raise CommandError("Wagtail has no default site; run migrations first.") from error

        page = StandardPage.objects.filter(
            slug="bienvenue",
            path__startswith=root_page.path,
        ).first()
        if page is not None:
            # La commande tourne à chaque démarrage du Compose : ne jamais écraser
            # les modifications faites par un éditeur dans le CMS.
            self.stdout.write(f"Page de démonstration déjà présente : {page.url_path}")
            return

        page = StandardPage(
            title="Bienvenue sur Africa-Chain",
            slug="bienvenue",
            intro="Le socle technique du hub logistique est prêt.",
        )
        root_page.add_child(instance=page)
        page.save_revision().publish()
        self.stdout.write(self.style.SUCCESS(f"Page de démonstration publiée : {page.url_path}"))
