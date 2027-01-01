from django.db import migrations

KIND_ALIASES = {
    "type-acteur": "actor_type",
}


def _copy_taxonomy_kinds(apps, database):
    DirectoryTaxonomy = apps.get_model("directory", "DirectoryTaxonomy")
    TaxonKind = apps.get_model("taxonomy", "TaxonKind")
    kinds = {}

    for old_kind in DirectoryTaxonomy.objects.using(database).all():
        code = KIND_ALIASES.get(old_kind.slug, old_kind.slug)
        kind, created = TaxonKind.objects.using(database).get_or_create(
            code=code,
            defaults={
                "label_fr": old_kind.label_fr,
                "label_en": old_kind.label_en,
                "label_ar": old_kind.label_ar,
                "is_active": old_kind.is_active,
                "sort_order": old_kind.sort_order,
            },
        )
        if not created and (
            kind.label_fr != old_kind.label_fr
            or kind.label_en != old_kind.label_en
            or kind.label_ar != old_kind.label_ar
        ):
            raise RuntimeError(
                f"Conflicting labels for taxonomy kind '{code}'. "
                "Resolve the mapping before applying this migration."
            )
        if not created and (
            kind.is_active != old_kind.is_active or kind.sort_order != old_kind.sort_order
        ):
            kind.is_active = old_kind.is_active
            kind.sort_order = old_kind.sort_order
            kind.save(using=database, update_fields=["is_active", "sort_order"])
        kinds[old_kind.pk] = kind
    return kinds


def _copy_taxons(apps, database, kinds):
    DirectoryTerm = apps.get_model("directory", "DirectoryTerm")
    Taxon = apps.get_model("taxonomy", "Taxon")
    taxons = {}

    for old_taxon in DirectoryTerm.objects.using(database).select_related("taxonomy"):
        kind = kinds[old_taxon.taxonomy_id]
        taxon, created = Taxon.objects.using(database).get_or_create(
            kind_id=kind.pk,
            slug=old_taxon.slug,
            defaults={
                "label_fr": old_taxon.label_fr,
                "label_en": old_taxon.label_en,
                "label_ar": old_taxon.label_ar,
                "is_active": old_taxon.is_active,
                "sort_order": old_taxon.sort_order,
            },
        )
        if not created and (
            taxon.label_fr != old_taxon.label_fr
            or taxon.label_en != old_taxon.label_en
            or taxon.label_ar != old_taxon.label_ar
            or taxon.is_active != old_taxon.is_active
            or taxon.sort_order != old_taxon.sort_order
        ):
            raise RuntimeError(
                f"Conflicting labels for taxon '{kind.code}/{old_taxon.slug}'. "
                "Resolve the mapping before applying this migration."
            )
        taxons[old_taxon.pk] = taxon
    return taxons


def _copy_countries(apps, database):
    DirectoryCountry = apps.get_model("directory", "DirectoryCountry")
    Taxon = apps.get_model("taxonomy", "Taxon")
    TaxonKind = apps.get_model("taxonomy", "TaxonKind")
    Organization = apps.get_model("directory", "Organization")
    country_kind = TaxonKind.objects.using(database).get(code="country")
    countries = {}

    for old_country in DirectoryCountry.objects.using(database).all():
        slug = old_country.code.lower()
        taxon, created = Taxon.objects.using(database).get_or_create(
            kind_id=country_kind.pk,
            code=old_country.code,
            defaults={
                "slug": slug,
                "label_fr": old_country.label_fr,
                "label_en": old_country.label_en,
                "label_ar": old_country.label_ar,
                "is_active": old_country.code == "MA",
            },
        )
        if not created and (
            taxon.label_fr != old_country.label_fr
            or taxon.label_en != old_country.label_en
            or taxon.label_ar != old_country.label_ar
        ):
            raise RuntimeError(
                f"Conflicting labels for country '{old_country.code}'. "
                "Resolve the mapping before applying this migration."
            )
        if taxon.is_active != (old_country.code == "MA"):
            taxon.is_active = old_country.code == "MA"
            taxon.save(using=database, update_fields=["is_active"])
        countries[old_country.pk] = taxon

    if not DirectoryCountry.objects.using(database).filter(code="MA").exists():
        Taxon.objects.using(database).get_or_create(
            kind_id=country_kind.pk,
            code="MA",
            defaults={
                "slug": "ma",
                "label_fr": "Maroc",
                "label_en": "Morocco",
                "label_ar": "المغرب",
                "is_active": True,
            },
        )

    for organization in Organization.objects.using(database).all():
        organization.country_taxon = countries[organization.country_id]
        organization.save(using=database, update_fields=["country_taxon"])
    return countries


def copy_legacy_taxonomies(apps, schema_editor):
    database = schema_editor.connection.alias
    kinds = _copy_taxonomy_kinds(apps, database)
    taxons = _copy_taxons(apps, database, kinds)
    _copy_countries(apps, database)

    Organization = apps.get_model("directory", "Organization")
    for organization in Organization.objects.using(database).prefetch_related("taxons"):
        for old_taxon in organization.taxons.all():
            organization.taxa.add(taxons[old_taxon.pk])


def clear_new_relationships(apps, schema_editor):
    database = schema_editor.connection.alias
    Organization = apps.get_model("directory", "Organization")
    Organization.objects.using(database).update(country_taxon=None)
    for organization in Organization.objects.using(database).all():
        organization.taxa.clear()


class Migration(migrations.Migration):
    dependencies = [
        ("directory", "0002_organization_country_taxon_organization_taxa"),
    ]

    operations = [
        migrations.RunPython(copy_legacy_taxonomies, clear_new_relationships),
    ]
