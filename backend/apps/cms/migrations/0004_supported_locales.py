from django.db import migrations

CONTENT_LOCALES = ("fr", "en", "ar")


def create_content_locales(apps, schema_editor):
    Locale = apps.get_model("wagtailcore", "Locale")
    for language_code in CONTENT_LOCALES:
        Locale.objects.get_or_create(language_code=language_code)


def remove_unused_content_locales(apps, schema_editor):
    Locale = apps.get_model("wagtailcore", "Locale")
    Page = apps.get_model("wagtailcore", "Page")
    for language_code in CONTENT_LOCALES:
        if language_code == "fr":
            continue
        locale = Locale.objects.filter(language_code=language_code).first()
        if locale and not Page.objects.filter(locale_id=locale.pk).exists():
            locale.delete()


class Migration(migrations.Migration):
    dependencies = [
        ("cms", "0003_glossarypage_intro"),
        ("wagtailcore", "0097_baselogentry_uuid_action_timestamp_indexes"),
    ]

    operations = [
        migrations.RunPython(create_content_locales, remove_unused_content_locales),
    ]
