from django.contrib.postgres.operations import TrigramExtension, UnaccentExtension
from django.db import migrations


class Migration(migrations.Migration):
    """Extensions requises par l'architecture (recherche et déduplication).

    `infra/postgres/init.sql` ne s'exécute qu'à la création du volume Docker local :
    la migration garantit leur présence dans la base de test et sur une base managée.
    """

    initial = True

    dependencies = []

    operations = [
        UnaccentExtension(),
        TrigramExtension(),
    ]
