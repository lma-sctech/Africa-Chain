import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import override_settings
from rest_framework.test import APIClient

from apps.accounts.models import AccountProfile
from apps.directory.models import (
    DirectoryClaim,
    DirectoryListing,
    Organization,
)
from apps.taxonomy.models import Taxon, TaxonKind


def create_member(*, username: str, email: str | None = None, verified: bool = True):
    email = email or f"{username}@example.test"
    user = get_user_model().objects.create_user(
        username=username,
        email=email,
        password="Safe-Password-9082",
    )
    AccountProfile.objects.create(
        user=user,
        email_normalized=email.strip().lower(),
        email_verified=verified,
    )
    return user


def create_directory_listing(
    *,
    name: str = "Société test",
    slug: str = "societe-test",
    country_code: str = "MA",
) -> DirectoryListing:
    country_kind = TaxonKind.objects.get(code="country")
    country, _ = Taxon.objects.get_or_create(
        kind=country_kind,
        code=country_code,
        defaults={
            "slug": country_code.lower(),
            "label_fr": "Maroc" if country_code == "MA" else "Pays test",
            "label_en": "Morocco" if country_code == "MA" else "Test country",
            "is_active": country_code == "MA",
        },
    )
    organization = Organization.objects.create(
        legal_name=name,
        slug=slug,
        city="Ville test",
        country=country,
        verification_status=Organization.VerificationStatus.VERIFIED,
    )
    return DirectoryListing.objects.create(
        organization=organization,
        status=DirectoryListing.Status.PUBLISHED,
        public_description="Description publiable",
    )


@pytest.mark.django_db
def test_directory_endpoints_start_empty():
    client = APIClient()

    response = client.get("/api/v1/directory/organizations/")
    countries = client.get("/api/v1/directory/countries/")
    taxonomies = client.get("/api/v1/directory/taxonomies/")

    assert response.status_code == 200
    assert response.json()["count"] == 0
    assert response.json()["results"] == []
    assert countries.json() == []
    assert taxonomies.json() == []


@pytest.mark.django_db
def test_public_directory_remains_closed_until_enabled():
    create_directory_listing()

    response = APIClient().get("/api/v1/directory/organizations/")

    assert response.status_code == 200
    assert response.json()["count"] == 0


@pytest.mark.django_db
def test_unverified_organization_cannot_publish_its_listing():
    country = Taxon.objects.get(kind__code="country", code="MA")
    organization = Organization.objects.create(
        legal_name="Organisation à vérifier",
        slug="organisation-a-verifier",
        country=country,
    )
    listing = DirectoryListing(organization=organization, status=DirectoryListing.Status.PUBLISHED)

    with pytest.raises(ValidationError):
        listing.save()
    assert not DirectoryListing.objects.filter(organization=organization).exists()


@pytest.mark.django_db
@override_settings(DIRECTORY_PUBLIC_LISTINGS_ENABLED=True)
def test_public_directory_only_returns_published_verified_listings():
    draft = create_directory_listing(slug="brouillon")
    draft.status = DirectoryListing.Status.DRAFT
    draft.save()
    unverified = create_directory_listing(name="À vérifier", slug="a-verifier", country_code="SN")
    unverified.organization.verification_status = Organization.VerificationStatus.UNVERIFIED
    unverified.organization.save()
    published = create_directory_listing(name="Publié", slug="publie", country_code="MA")

    response = APIClient().get("/api/v1/directory/organizations/")

    assert response.status_code == 200
    assert [item["slug"] for item in response.json()["results"]] == [published.organization.slug]


@pytest.mark.django_db
@override_settings(DIRECTORY_PUBLIC_LISTINGS_ENABLED=True)
def test_directory_detail_only_returns_published_verified_listings():
    published = create_directory_listing(slug="publie")
    draft = create_directory_listing(name="Brouillon", slug="brouillon", country_code="SN")
    draft.status = DirectoryListing.Status.DRAFT
    draft.save()

    client = APIClient()
    published_response = client.get(
        f"/api/v1/directory/organizations/{published.organization.slug}/"
    )
    draft_response = client.get(f"/api/v1/directory/organizations/{draft.organization.slug}/")

    assert published_response.status_code == 200
    assert published_response.json()["slug"] == published.organization.slug
    assert draft_response.status_code == 404


@pytest.mark.django_db
@override_settings(DIRECTORY_PUBLIC_LISTINGS_ENABLED=True)
def test_directory_search_and_filters_use_database_taxonomies():
    listing = create_directory_listing(name="Port logistique", slug="port-logistique")
    taxonomy = TaxonKind.objects.get(code="actor_type")
    term = Taxon.objects.create(
        kind=taxonomy,
        slug="port",
        label_fr="Port",
    )
    listing.organization.taxons.add(term)
    client = APIClient()

    response = client.get(
        "/api/v1/directory/organizations/",
        {"q": "logistique", "country": "MA", "taxonomy": "type-acteur", "term": term.slug},
    )
    missing_response = client.get("/api/v1/directory/organizations/", {"term": "inconnu"})

    assert response.status_code == 200
    assert [item["slug"] for item in response.json()["results"]] == [listing.organization.slug]
    assert missing_response.json()["count"] == 0


@pytest.mark.django_db
@override_settings(DIRECTORY_PUBLIC_LISTINGS_ENABLED=True)
def test_directory_pagination_returns_stable_pages_and_total_count():
    create_directory_listing(name="Organisation A", slug="organisation-a", country_code="MA")
    create_directory_listing(name="Organisation B", slug="organisation-b", country_code="MA")
    client = APIClient()

    first_page = client.get(
        "/api/v1/directory/organizations/",
        {"page": 1, "page_size": 1},
    )
    second_page = client.get(
        "/api/v1/directory/organizations/",
        {"page": 2, "page_size": 1},
    )

    assert first_page.status_code == 200
    assert first_page.json()["count"] == 2
    assert [item["slug"] for item in first_page.json()["results"]] == ["organisation-a"]
    assert first_page.json()["next"] is not None
    assert second_page.status_code == 200
    assert second_page.json()["count"] == 2
    assert [item["slug"] for item in second_page.json()["results"]] == ["organisation-b"]
    assert second_page.json()["previous"] is not None


@pytest.mark.django_db
@override_settings(DIRECTORY_PUBLIC_LISTINGS_ENABLED=True, DIRECTORY_CLAIMS_ENABLED=False)
def test_claim_submission_is_disabled_until_explicitly_enabled():
    listing = create_directory_listing()
    user = get_user_model().objects.create_user(username="claimer", password="test-password")
    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(
        "/api/v1/directory/claims/",
        {"organization": listing.organization.slug},
        format="json",
    )

    assert response.status_code == 503


@pytest.mark.django_db
@override_settings(DIRECTORY_PUBLIC_LISTINGS_ENABLED=True, DIRECTORY_CLAIMS_ENABLED=True)
def test_claim_submission_requires_authentication():
    listing = create_directory_listing()

    response = APIClient().post(
        "/api/v1/directory/claims/",
        {"organization": listing.organization.slug},
        format="json",
    )

    assert response.status_code in {401, 403}
    assert listing.organization.claims.count() == 0


@pytest.mark.django_db
@override_settings(DIRECTORY_PUBLIC_LISTINGS_ENABLED=True, DIRECTORY_CLAIMS_ENABLED=True)
def test_authenticated_claim_submission_creates_a_pending_review():
    listing = create_directory_listing()
    user = create_member(username="claimer")
    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(
        "/api/v1/directory/claims/",
        {
            "organization": listing.organization.slug,
            "evidence_url": "https://example.test/verification",
            "message": "Je représente cette organisation.",
        },
        format="json",
    )

    assert response.status_code == 201
    assert response.json()["organization"] == listing.organization.slug
    assert listing.organization.claims.get().claimant == user
    assert listing.organization.claims.get().status == "pending"


@pytest.mark.django_db
@override_settings(DIRECTORY_PUBLIC_LISTINGS_ENABLED=True, DIRECTORY_CLAIMS_ENABLED=True)
def test_claim_submission_requires_verified_current_account_email():
    listing = create_directory_listing()
    unverified = create_member(username="unverified", verified=False)
    stale_email = create_member(username="stale-email")
    stale_email.email = "changed@example.test"
    stale_email.save(update_fields=["email"])

    for user in (unverified, stale_email):
        client = APIClient()
        client.force_authenticate(user=user)
        response = client.post(
            "/api/v1/directory/claims/",
            {"organization": listing.organization.slug},
            format="json",
        )
        assert response.status_code == 403

    assert listing.organization.claims.count() == 0


@pytest.mark.django_db
@override_settings(DIRECTORY_PUBLIC_LISTINGS_ENABLED=True, DIRECTORY_CLAIMS_ENABLED=True)
def test_staff_member_cannot_submit_a_claim():
    listing = create_directory_listing()
    user = create_member(username="directory-staff")
    user.is_staff = True
    user.save(update_fields=["is_staff"])
    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(
        "/api/v1/directory/claims/",
        {"organization": listing.organization.slug},
        format="json",
    )

    assert response.status_code == 403
    assert listing.organization.claims.count() == 0


@pytest.mark.django_db
@override_settings(PUBLIC_ACCOUNTS_ENABLED=True, DIRECTORY_PUBLIC_LISTINGS_ENABLED=True)
def test_member_cannot_create_or_publish_directory_listings():
    listing = create_directory_listing()
    member = create_member(username="member-cannot-publish")
    client = APIClient()
    client.force_authenticate(user=member)

    create_response = client.post(
        "/api/v1/directory/organizations/",
        {"legal_name": "Fiche non autorisée"},
        format="json",
    )
    update_response = client.patch(
        f"/api/v1/directory/organizations/{listing.organization.slug}/",
        {"status": DirectoryListing.Status.PUBLISHED},
        format="json",
    )

    assert create_response.status_code == 405
    assert update_response.status_code == 405
    listing.refresh_from_db()
    assert listing.status == DirectoryListing.Status.PUBLISHED


@pytest.mark.django_db
@override_settings(
    PUBLIC_ACCOUNTS_ENABLED=True,
    DIRECTORY_PUBLIC_LISTINGS_ENABLED=True,
    DIRECTORY_CLAIMS_ENABLED=True,
)
def test_member_claim_history_is_scoped_to_session_and_never_exposes_review_notes():
    first_listing = create_directory_listing(name="Société A", slug="societe-a")
    second_listing = create_directory_listing(name="Société B", slug="societe-b")
    first_user = create_member(username="member-a")
    second_user = create_member(username="member-b")
    first_claim = DirectoryClaim.objects.create(
        claimant=first_user,
        organization=first_listing.organization,
        message="Ma demande personnelle.",
        review_notes="Note interne confidentielle.",
    )
    DirectoryClaim.objects.create(
        claimant=second_user,
        organization=second_listing.organization,
        message="Demande de l’autre membre.",
    )
    client = APIClient()
    client.force_authenticate(user=first_user)

    response = client.get("/api/v1/directory/claims/?claimant=member-b")

    assert response.status_code == 200
    assert response.json()["count"] == 1
    assert [item["id"] for item in response.json()["results"]] == [first_claim.pk]
    assert response.json()["results"][0]["organization_slug"] == "societe-a"
    assert response.json()["results"][0]["message"] == "Ma demande personnelle."
    assert "review_notes" not in response.json()["results"][0]


@pytest.mark.django_db
@override_settings(DIRECTORY_PUBLIC_LISTINGS_ENABLED=True, DIRECTORY_CLAIMS_ENABLED=True)
def test_claim_submission_rejects_inactive_country_organizations():
    listing = create_directory_listing(country_code="SN")
    user = create_member(username="inactive-country")
    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(
        "/api/v1/directory/claims/",
        {"organization": listing.organization.slug},
        format="json",
    )

    assert response.status_code == 400
    assert listing.organization.claims.count() == 0


@pytest.mark.django_db
@override_settings(DIRECTORY_PUBLIC_LISTINGS_ENABLED=True, DIRECTORY_CLAIMS_ENABLED=True)
def test_duplicate_pending_claim_returns_conflict_without_creating_another_claim():
    listing = create_directory_listing()
    user = create_member(username="duplicate-claimer")
    client = APIClient()
    client.force_authenticate(user=user)
    payload = {"organization": listing.organization.slug, "message": "Demande de test."}

    first = client.post("/api/v1/directory/claims/", payload, format="json")
    duplicate = client.post("/api/v1/directory/claims/", payload, format="json")

    assert first.status_code == 201
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"]
    assert listing.organization.claims.count() == 1


@pytest.mark.django_db(transaction=True)
def test_taxonomy_data_migration_preserves_legacy_annuaire_values():
    migrate_from = [
        ("taxonomy", "0002_seed_taxon_kinds"),
        ("directory", "0002_organization_country_taxon_organization_taxa"),
    ]
    migrate_to = [
        ("taxonomy", "0002_seed_taxon_kinds"),
        ("directory", "0003_copy_legacy_taxonomies"),
    ]
    executor = MigrationExecutor(connection)
    executor.migrate(migrate_from)
    old_apps = executor.loader.project_state(migrate_from).apps
    DirectoryCountry = old_apps.get_model("directory", "DirectoryCountry")
    DirectoryTaxonomy = old_apps.get_model("directory", "DirectoryTaxonomy")
    DirectoryTerm = old_apps.get_model("directory", "DirectoryTerm")
    LegacyOrganization = old_apps.get_model("directory", "Organization")
    country = DirectoryCountry.objects.create(
        code="MA",
        label_fr="Maroc",
        label_en="Morocco",
        label_ar="المغرب",
    )
    taxonomy = DirectoryTaxonomy.objects.create(slug="type-acteur", label_fr="Type d’acteur")
    term = DirectoryTerm.objects.create(taxonomy=taxonomy, slug="port", label_fr="Port")
    unknown_taxonomy = DirectoryTaxonomy.objects.create(
        slug="unknown-sector",
        label_fr="Secteur à examiner",
    )
    unknown_term = DirectoryTerm.objects.create(
        taxonomy=unknown_taxonomy,
        slug="service-special",
        label_fr="Service spécial",
    )
    organization = LegacyOrganization.objects.create(
        legal_name="Port test",
        slug="port-test",
        country=country,
    )
    organization.taxons.add(term, unknown_term)

    try:
        MigrationExecutor(connection).migrate(migrate_to)
        new_apps = MigrationExecutor(connection).loader.project_state(migrate_to).apps
        TaxonModel = new_apps.get_model("taxonomy", "Taxon")
        TaxonKindModel = new_apps.get_model("taxonomy", "TaxonKind")
        OrganizationAtCopy = new_apps.get_model("directory", "Organization")
        migrated_kind = TaxonKindModel.objects.get(code="actor_type")
        preserved_kind = TaxonKindModel.objects.get(code="unknown-sector")
        migrated_term = TaxonModel.objects.get(kind=migrated_kind, slug="port")
        preserved_term = TaxonModel.objects.get(
            kind=preserved_kind,
            slug="service-special",
        )
        migrated_organization = OrganizationAtCopy.objects.get(slug="port-test")
        assert migrated_organization.country_taxon.code == "MA"
        assert set(migrated_organization.taxa.all()) == {migrated_term, preserved_term}
    finally:
        MigrationExecutor(connection).migrate(
            MigrationExecutor(connection).loader.graph.leaf_nodes()
        )
