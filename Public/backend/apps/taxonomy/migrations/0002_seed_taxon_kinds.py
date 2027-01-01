from django.db import migrations

KINDS = [
    ("theme", "Thème"),
    ("sector", "Secteur"),
    ("mode", "Mode de transport"),
    ("country", "Pays"),
    ("region", "Région"),
    ("route", "Corridor / route"),
    ("actor_type", "Type d’acteur"),
    ("persona", "Persona"),
]


def create_kinds(apps, schema_editor):
    TaxonKind = apps.get_model("taxonomy", "TaxonKind")
    database = schema_editor.connection.alias
    for sort_order, (code, label_fr) in enumerate(KINDS):
        TaxonKind.objects.using(database).get_or_create(
            code=code,
            defaults={"label_fr": label_fr, "sort_order": sort_order},
        )


class Migration(migrations.Migration):
    dependencies = [
        ("taxonomy", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_kinds, migrations.RunPython.noop),
    ]
