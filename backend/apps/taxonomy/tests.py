import pytest
from django.core.exceptions import ValidationError
from rest_framework.test import APIClient

from apps.taxonomy.models import Taxon, TaxonKind


@pytest.mark.django_db
def test_taxon_labels_fall_back_to_french():
    kind = TaxonKind.objects.get(code="theme")
    taxon = Taxon.objects.create(
        kind=kind,
        slug="commerce",
        label_fr="Commerce",
    )

    assert taxon.label_for("ar") == "Commerce"
    assert taxon.label_for("en") == "Commerce"


@pytest.mark.django_db
def test_country_taxon_requires_an_iso_alpha2_code():
    kind = TaxonKind.objects.get(code="country")
    taxon = Taxon(kind=kind, slug="unknown", label_fr="Pays inconnu")

    with pytest.raises(ValidationError, match="code"):
        taxon.full_clean()


@pytest.mark.django_db
def test_taxon_parent_must_share_kind_and_hierarchy_must_be_acyclic():
    theme_kind = TaxonKind.objects.get(code="theme")
    mode_kind = TaxonKind.objects.get(code="mode")
    parent = Taxon.objects.create(
        kind=theme_kind,
        slug="transport",
        label_fr="Transport",
    )
    child = Taxon.objects.create(
        kind=theme_kind,
        slug="maritime",
        label_fr="Maritime",
        parent=parent,
    )
    wrong_parent = Taxon(
        kind=mode_kind,
        slug="wrong-parent",
        label_fr="Parent incorrect",
        parent=parent,
    )
    parent.parent = child

    with pytest.raises(ValidationError, match="parent"):
        wrong_parent.full_clean()
    with pytest.raises(ValidationError, match="cycle"):
        parent.full_clean()


@pytest.mark.django_db
def test_public_taxonomy_api_filters_by_kind_and_localizes_labels():
    theme_kind = TaxonKind.objects.get(code="theme")
    Taxon.objects.create(
        kind=theme_kind,
        slug="commerce",
        label_fr="Commerce",
        label_en="Trade",
    )
    Taxon.objects.create(
        kind=theme_kind,
        slug="inactive",
        label_fr="Inactif",
        is_active=False,
    )

    client = APIClient()
    kinds = client.get("/api/v1/taxonomy/kinds/")
    taxa = client.get(
        "/api/v1/taxonomy/taxa/",
        {"kind": "theme", "locale": "en"},
    )
    inactive = client.get(
        "/api/v1/taxonomy/taxa/",
        {"kind": "theme", "active": "false"},
    )
    invalid_locale = client.get("/api/v1/taxonomy/taxa/", {"locale": "de"})

    assert kinds.status_code == 200
    assert "theme" in [item["code"] for item in kinds.json()]
    assert taxa.status_code == 200
    assert [item["slug"] for item in taxa.json()["results"]] == ["commerce"]
    assert taxa.json()["results"][0]["kind_label"] == "Thème"
    assert taxa.json()["results"][0]["label"] == "Trade"
    assert [item["slug"] for item in inactive.json()["results"]] == ["inactive"]
    assert invalid_locale.status_code == 400
