from datetime import date, timedelta
from io import BytesIO
from types import SimpleNamespace

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import transaction
from django.test import Client, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image as PillowImage
from wagtail.images import get_image_model
from wagtail.models import GroupPagePermission, Site, Workflow, WorkflowPage, WorkflowTask

from apps.cms.access_roles import (
    DIRECTORY_REVIEWER_GROUP_NAME,
    EDITOR_GROUP_NAME,
    EDITORIAL_TASK_NAME,
    EDITORIAL_WORKFLOW_NAME,
    PUBLISHER_GROUP_NAME,
)
from apps.cms.models import (
    EventPage,
    NewsPage,
    RegulationPage,
    ResourcePage,
    StandardPage,
)
from apps.cms.workflows import DistinctSubmitterApprovalTask
from apps.taxonomy.models import Taxon, TaxonKind


def create_published_page(slug: str, intro: str = "Contenu publié") -> StandardPage:
    root_page = Site.objects.get(is_default_site=True).root_page
    page = StandardPage(
        title=f"Page {slug}",
        slug=slug,
        intro=intro,
    )
    root_page.add_child(instance=page)
    page.save_revision().publish()
    return page


def create_test_png() -> SimpleUploadedFile:
    image = PillowImage.new("RGB", (1600, 900), color=(40, 80, 120))
    stream = BytesIO()
    image.save(stream, format="PNG")
    return SimpleUploadedFile(
        "actualite-test.png",
        stream.getvalue(),
        content_type="image/png",
    )


@pytest.mark.django_db
def test_bootstrap_demo_page_does_not_overwrite_editor_changes():
    with override_settings(DEBUG=True):
        call_command("bootstrap_demo_page")
    page = StandardPage.objects.get(slug="bienvenue")
    assert page.live

    page.title = "Titre modifié par un éditeur"
    page.save_revision().publish()

    with override_settings(DEBUG=True):
        call_command("bootstrap_demo_page")

    page.refresh_from_db()
    assert page.title == "Titre modifié par un éditeur"
    assert StandardPage.objects.filter(slug="bienvenue").count() == 1


@pytest.mark.django_db
def test_bootstrap_demo_page_is_disabled_outside_debug():
    with override_settings(DEBUG=False):
        with pytest.raises(CommandError, match="réservée aux environnements de développement"):
            call_command("bootstrap_demo_page")

    assert not StandardPage.objects.filter(slug="bienvenue").exists()


@pytest.mark.django_db
def test_published_standard_page_is_available_from_wagtail_api():
    page = create_published_page("page-de-test", "Contenu public")

    response = Client().get(
        "/api/v2/pages/",
        {"type": "cms.standardpage", "fields": "title,intro"},
    )

    assert response.status_code == 200
    assert any(item["title"] == page.title for item in response.json()["items"])


@pytest.mark.django_db
def test_access_role_provisioning_is_idempotent_and_least_privileged():
    member = get_user_model().objects.create_user(username="ordinary-member")

    call_command("configure_access_roles")
    call_command("configure_access_roles")

    editor = Group.objects.get(name=EDITOR_GROUP_NAME)
    publisher = Group.objects.get(name=PUBLISHER_GROUP_NAME)
    directory_reviewer = Group.objects.get(name=DIRECTORY_REVIEWER_GROUP_NAME)
    root_page = Site.objects.get(is_default_site=True).root_page
    editor_permissions = set(
        GroupPagePermission.objects.filter(group=editor, page=root_page).values_list(
            "permission__codename", flat=True
        )
    )
    assert editor_permissions == {"add_page", "change_page"}
    assert not GroupPagePermission.objects.filter(group=publisher).exists()
    assert not GroupPagePermission.objects.filter(group=directory_reviewer).exists()
    assert set(directory_reviewer.permissions.values_list("codename", flat=True)) == {
        "add_organization",
        "change_organization",
        "view_organization",
        "add_directorylisting",
        "change_directorylisting",
        "view_directorylisting",
        "change_directoryclaim",
        "view_directoryclaim",
    }
    assert not directory_reviewer.permissions.filter(codename__startswith="delete_").exists()
    assert not directory_reviewer.permissions.filter(codename="access_admin").exists()
    assert not member.is_staff
    assert Workflow.objects.filter(name=EDITORIAL_WORKFLOW_NAME, active=True).count() == 1
    workflow = Workflow.objects.get(name=EDITORIAL_WORKFLOW_NAME)
    task = workflow.workflow_tasks.get().task.specific
    assert isinstance(task, DistinctSubmitterApprovalTask)
    assert task.name == EDITORIAL_TASK_NAME
    assert list(task.groups.all()) == [publisher]
    assert WorkflowPage.objects.filter(page=root_page, workflow=workflow).count() == 1
    assert WorkflowTask.objects.filter(workflow=workflow).count() == 1


@pytest.mark.django_db
def test_wagtail_editor_and_directory_reviewer_back_offices_are_separate():
    call_command("configure_access_roles")
    user_model = get_user_model()
    editor = user_model.objects.create_user(username="content-editor", is_staff=True)
    editor.groups.add(Group.objects.get(name=EDITOR_GROUP_NAME))
    directory_reviewer = user_model.objects.create_user(
        username="directory-reviewer",
        is_staff=True,
    )
    directory_reviewer.groups.add(Group.objects.get(name=DIRECTORY_REVIEWER_GROUP_NAME))

    editor_client = Client()
    editor_client.force_login(editor)
    reviewer_client = Client()
    reviewer_client.force_login(directory_reviewer)

    assert editor_client.get("/cms/").status_code == 200
    assert editor_client.get(reverse("directory_admin:index")).status_code == 302
    assert reviewer_client.get(reverse("directory_admin:index")).status_code == 200
    assert reviewer_client.get("/cms/").status_code in {302, 403}
    assert directory_reviewer.has_perm("directory.add_organization")
    assert directory_reviewer.has_perm("directory.change_organization")
    assert directory_reviewer.has_perm("directory.add_directorylisting")
    assert directory_reviewer.has_perm("directory.change_directorylisting")
    assert directory_reviewer.has_perm("directory.change_directoryclaim")
    assert not directory_reviewer.has_perm("directory.delete_directorylisting")
    assert not directory_reviewer.has_perm("wagtailcore.publish_page")

    root_page = Site.objects.get(is_default_site=True).root_page
    draft = StandardPage(title="Brouillon", slug="brouillon")
    root_page.add_child(instance=draft)
    draft.save_revision(user=editor)
    page_permissions = draft.permissions_for_user(editor)
    assert page_permissions.can_edit()
    assert page_permissions.can_submit_for_moderation()
    assert not page_permissions.can_publish()
    assert not draft.permissions_for_user(directory_reviewer).can_publish()


@pytest.mark.django_db
def test_member_cannot_access_either_back_office():
    member = get_user_model().objects.create_user(username="public-member", is_staff=False)
    client = Client()
    client.force_login(member)

    assert client.get(reverse("directory_admin:index")).status_code == 302
    assert client.get("/cms/").status_code in {302, 403}


@pytest.mark.django_db
def test_editor_and_publisher_groups_cannot_be_combined():
    call_command("configure_access_roles")
    user = get_user_model().objects.create_user(username="role-overlap")
    user.groups.add(Group.objects.get(name=EDITOR_GROUP_NAME))

    with pytest.raises(ValidationError, match="ne peut pas cumuler"):
        with transaction.atomic():
            user.groups.add(Group.objects.get(name=PUBLISHER_GROUP_NAME))

    assert set(user.groups.values_list("name", flat=True)) == {EDITOR_GROUP_NAME}


@pytest.mark.django_db
def test_workflow_task_denies_self_approval_even_for_superusers():
    call_command("configure_access_roles")
    user_model = get_user_model()
    submitter = user_model.objects.create_superuser(
        username="workflow-submitter",
        email="submitter@example.test",
        password="Safe-Password-9082",
    )
    publisher = user_model.objects.create_user(username="workflow-publisher", is_staff=True)
    publisher_group = Group.objects.get(name=PUBLISHER_GROUP_NAME)
    publisher.groups.add(publisher_group)
    task = DistinctSubmitterApprovalTask.objects.get(name=EDITORIAL_TASK_NAME)
    workflow_state = SimpleNamespace(requested_by_id=submitter.pk)
    page = SimpleNamespace(current_workflow_state=workflow_state)
    task_state = SimpleNamespace(workflow_state=workflow_state)

    assert task.get_actions(page, submitter) == []
    assert task.get_actions(page, publisher)
    with pytest.raises(PermissionDenied):
        task.on_action(task_state, submitter, "approve")


@pytest.mark.django_db
def test_news_page_exposes_localized_taxons_and_supports_taxon_filters():
    theme_kind = TaxonKind.objects.get(code="theme")
    theme = Taxon.objects.create(
        kind=theme_kind,
        slug="commerce",
        label_fr="Commerce",
        label_en="Trade",
    )
    root_page = Site.objects.get(is_default_site=True).root_page
    index_page = StandardPage(title="Actualités", slug="actualites")
    root_page.add_child(instance=index_page)
    index_page.save_revision().publish()
    article = NewsPage(
        title="Actualité classée",
        slug="actualite-classee",
        intro="Résumé.",
        body="Corps.",
        source_name="Source",
        source_url="https://example.test/actualite",
    )
    index_page.add_child(instance=article)
    article.themes.add(theme)
    article.save_revision().publish()

    response = Client().get(
        "/api/v2/pages/",
        {
            "type": "cms.NewsPage",
            "locale": "fr",
            "theme": "commerce",
            "fields": "title,themes",
        },
    )

    assert response.status_code == 200
    assert response.json()["meta"]["total_count"] == 1
    assert response.json()["items"][0]["themes"] == [
        {"kind": "theme", "slug": "commerce", "code": "", "label": "Commerce"}
    ]


@pytest.mark.django_db
def test_news_page_children_can_be_listed_for_news():
    root_page = Site.objects.get(is_default_site=True).root_page
    index_page = StandardPage(title="Actualités", slug="actualites")
    root_page.add_child(instance=index_page)
    index_page.save_revision().publish()

    article = NewsPage(
        title="Information éditoriale",
        slug="information-editoriale",
        intro="Résumé éditorial.",
        body="Corps éditorial.",
        source_name="Source de test",
        source_url="https://example.test/actualite",
    )
    index_page.add_child(instance=article)
    article.save_revision().publish()
    sibling = NewsPage(
        title="Actualité hors rubrique",
        slug="actualite-hors-rubrique",
        intro="Résumé éditorial.",
        body="Corps éditorial.",
        source_name="Source de test",
        source_url="https://example.test/actualite",
    )
    root_page.add_child(instance=sibling)
    sibling.save_revision().publish()

    response = Client().get(
        "/api/v2/pages/",
        {
            "type": "cms.NewsPage",
            "child_of": index_page.id,
            "locale": "fr",
            "fields": "intro,body,source_name,source_url",
            "order": "-first_published_at",
        },
    )

    assert response.status_code == 200
    assert response.json()["meta"]["total_count"] == 1
    assert response.json()["items"][0]["title"] == article.title
    assert response.json()["items"][0]["meta"]["slug"] != sibling.slug


@pytest.mark.django_db
def test_regulations_api_orders_before_limiting_by_issue_date():
    root_page = Site.objects.get(is_default_site=True).root_page
    undated = RegulationPage(
        title="Réglementation sans date",
        slug="reglementation-sans-date",
        source_name="Autorité",
        source_url="https://example.test/texte",
    )
    root_page.add_child(instance=undated)
    undated.save_revision().publish()
    for day in range(1, 8):
        page = RegulationPage(
            title=f"Réglementation {day}",
            slug=f"reglementation-{day}",
            source_name="Autorité",
            source_url="https://example.test/texte",
            issue_date=date(2026, 1, day),
        )
        root_page.add_child(instance=page)
        page.save_revision().publish()

    response = Client().get(
        "/api/v2/pages/",
        {
            "type": "cms.RegulationPage",
            "fields": "issue_date",
            "locale": "fr",
            "limit": 6,
            "order": "-issue_date",
        },
    )

    assert response.status_code == 200
    assert response.json()["meta"]["total_count"] == 8
    assert [item["issue_date"] for item in response.json()["items"]] == [
        "2026-01-07",
        "2026-01-06",
        "2026-01-05",
        "2026-01-04",
        "2026-01-03",
        "2026-01-02",
    ]


@pytest.mark.django_db
def test_upcoming_events_are_filtered_and_ordered_before_pagination():
    root_page = Site.objects.get(is_default_site=True).root_page
    now = timezone.now()
    events = [
        EventPage(
            title="Événement passé",
            slug="evenement-passe-filtre",
            starts_at=now - timedelta(days=1),
        ),
        EventPage(
            title="Événement futur tardif",
            slug="evenement-futur-tardif",
            starts_at=now + timedelta(days=2),
        ),
        EventPage(
            title="Événement sans date",
            slug="evenement-sans-date-filtre",
        ),
        EventPage(
            title="Événement futur proche",
            slug="evenement-futur-proche",
            starts_at=now + timedelta(days=1),
        ),
    ]
    for event in events:
        root_page.add_child(instance=event)
        event.save_revision().publish()

    response = Client().get(
        "/api/v2/pages/",
        {
            "type": "cms.EventPage",
            "fields": "starts_at",
            "upcoming": "true",
            "order": "starts_at",
            "limit": 2,
        },
    )

    assert response.status_code == 200
    assert response.json()["meta"]["total_count"] == 3
    assert [item["meta"]["slug"] for item in response.json()["items"]] == [
        "evenement-futur-proche",
        "evenement-futur-tardif",
    ]


@pytest.mark.django_db
def test_upcoming_event_filter_keeps_undated_events_last_and_detail_accessible():
    root_page = Site.objects.get(is_default_site=True).root_page
    past = EventPage(
        title="Événement passé conservé",
        slug="evenement-passe-detail",
        starts_at=timezone.now() - timedelta(days=1),
    )
    undated = EventPage(title="Événement sans date dernier", slug="evenement-sans-date-dernier")
    for event in (past, undated):
        root_page.add_child(instance=event)
        event.save_revision().publish()

    listed = Client().get(
        "/api/v2/pages/",
        {
            "type": "cms.EventPage",
            "fields": "starts_at",
            "upcoming": "true",
            "order": "starts_at",
        },
    )
    detail = Client().get(
        "/api/v2/pages/",
        {"type": "cms.EventPage", "slug": past.slug, "fields": "starts_at"},
    )
    invalid = Client().get(
        "/api/v2/pages/",
        {"type": "cms.EventPage", "upcoming": "sometimes"},
    )

    assert listed.status_code == 200
    assert listed.json()["items"][-1]["meta"]["slug"] == undated.slug
    assert detail.status_code == 200
    assert detail.json()["items"][0]["meta"]["slug"] == past.slug
    assert 400 <= invalid.status_code < 500


@pytest.mark.django_db
def test_news_page_api_exposes_manual_image_and_requires_alt_text(tmp_path):
    with override_settings(MEDIA_ROOT=tmp_path):
        image_model = get_image_model()
        cover_image = image_model(title="Image de test", file=create_test_png())
        cover_image.save()

        root_page = Site.objects.get(is_default_site=True).root_page
        index_page = StandardPage(title="Actualités", slug="actualites")
        root_page.add_child(instance=index_page)
        index_page.save_revision().publish()

        news_page = NewsPage(
            title="Actualité éditoriale",
            slug="actualite-editoriale",
            intro="Résumé éditorial.",
            body="Corps de l’actualité.",
            source_name="Source de test",
            source_url="https://example.test/actualite",
            issue_date=date(2026, 5, 1),
            cover_image=cover_image,
            cover_image_alt="Illustration de test",
            cover_image_credit="Crédit de test",
        )
        index_page.add_child(instance=news_page)
        news_page.save_revision().publish()

        response = Client().get(
            "/api/v2/pages/",
            {
                "type": "cms.NewsPage",
                "child_of": index_page.id,
                "locale": "fr",
                "fields": (
                    "intro,body,source_name,source_url,issue_date,"
                    "cover_image_rendition,cover_image_alt,cover_image_credit"
                ),
            },
        )
        invalid_news_page = NewsPage(
            title="Actualité sans texte alternatif",
            intro="Résumé.",
            body="Corps.",
            source_name="Source de test",
            source_url="https://example.test/actualite",
            cover_image=cover_image,
        )

    assert response.status_code == 200
    item = response.json()["items"][0]
    assert item["body"] == "Corps de l’actualité."
    assert item["cover_image_alt"] == "Illustration de test"
    assert item["cover_image_credit"] == "Crédit de test"
    assert item["cover_image_rendition"]["full_url"].startswith(settings.WAGTAILAPI_BASE_URL)
    assert item["cover_image_rendition"]["width"] == 1200
    with pytest.raises(ValidationError, match="texte alternatif"):
        invalid_news_page.clean()


@pytest.mark.django_db
def test_root_redirects_to_frontend():
    response = Client().get("/")

    assert response.status_code == 302
    assert response["Location"].rstrip("/") == settings.FRONTEND_BASE_URL.rstrip("/")


@pytest.mark.django_db
def test_published_page_redirects_to_frontend_slug():
    page = create_published_page("page-publique")

    response = Client().get(f"/{page.slug}/")

    assert response.status_code == 302
    assert response["Location"] == f"{settings.FRONTEND_BASE_URL}/fr/{page.slug}/"


@pytest.mark.django_db
def test_page_api_detail_url_uses_configured_public_api_base():
    page = create_published_page("page-api")

    response = Client().get(
        "/api/v2/pages/",
        {"type": "cms.StandardPage", "fields": "title,intro"},
    )

    assert response.status_code == 200
    item = next(item for item in response.json()["items"] if item["meta"]["slug"] == page.slug)
    assert item["meta"]["detail_url"].startswith(
        f"{settings.WAGTAILAPI_BASE_URL.rstrip('/')}/api/v2/pages/"
    )


@pytest.mark.django_db
def test_page_preview_api_returns_draft_and_requires_token():
    page = create_published_page("page-apercu", "Version publiée")
    page.intro = "Version brouillon"
    preview = page.create_page_preview()

    response = Client().get(
        "/api/v2/page_preview/",
        {"content_type": page.get_content_type_str(), "token": preview.token},
    )
    client = Client()
    published_response = client.get(
        "/api/v2/pages/",
        {
            "type": "cms.StandardPage",
            "slug": page.slug,
            "fields": "title,intro",
        },
    )
    missing_token_response = client.get("/api/v2/page_preview/")

    assert response.status_code == 200
    assert response.json()["intro"] == "Version brouillon"
    assert published_response.json()["items"][0]["intro"] == "Version publiée"
    assert 400 <= missing_token_response.status_code < 500


@pytest.mark.django_db
def test_public_wagtail_routes_do_not_return_server_errors():
    create_published_page("page-sans-erreur")
    client = Client()
    responses = [
        client.get("/"),
        client.get("/page-sans-erreur/"),
        client.get("/cms/"),
        client.get("/cms/login/"),
        client.get("/api/v2/pages/"),
        client.get("/api/v2/page_preview/"),
    ]

    assert all(response.status_code != 500 for response in responses)


@pytest.mark.django_db
def test_published_regulation_exposes_structured_public_fields():
    root_page = Site.objects.get(is_default_site=True).root_page
    page = RegulationPage(
        title="Réglementation de démonstration",
        slug="reglementation-test",
        intro="Résumé éditorial.",
        source_name="Autorité de démonstration",
        source_url="https://example.test/texte",
        issue_date=date(2026, 1, 15),
    )
    root_page.add_child(instance=page)
    page.save_revision().publish()

    response = Client().get(
        "/api/v2/pages/",
        {
            "type": "cms.RegulationPage",
            "slug": page.slug,
            "fields": "intro,source_name,source_url,issue_date",
        },
    )

    assert response.status_code == 200
    item = response.json()["items"][0]
    assert item["title"] == page.title
    assert item["source_name"] == "Autorité de démonstration"
    assert item["source_url"] == "https://example.test/texte"
    assert item["issue_date"] == "2026-01-15"


@pytest.mark.django_db
def test_content_page_types_are_registered_with_wagtail_api():
    root_page = Site.objects.get(is_default_site=True).root_page
    pages = [
        ResourcePage(
            title="Guide de démonstration",
            slug="guide-test",
            intro="Description du guide.",
            resource_type=ResourcePage.ResourceType.GUIDE,
            resource_url="https://example.test/guide",
        ),
        EventPage(
            title="Événement de démonstration",
            slug="evenement-test",
            intro="Description de l’événement.",
            location="Lieu de démonstration",
        ),
    ]
    for page in pages:
        root_page.add_child(instance=page)
        page.save_revision().publish()

    client = Client()
    resource_response = client.get(
        "/api/v2/pages/",
        {
            "type": "cms.ResourcePage",
            "slug": "guide-test",
            "fields": "intro,resource_type,resource_url",
        },
    )
    event_response = client.get(
        "/api/v2/pages/",
        {
            "type": "cms.EventPage",
            "slug": "evenement-test",
            "fields": "intro,starts_at,ends_at,location,registration_url",
        },
    )

    assert resource_response.status_code == 200
    assert resource_response.json()["items"][0]["resource_type"] == "guide"
    assert event_response.status_code == 200
    assert event_response.json()["items"][0]["location"] == "Lieu de démonstration"


@pytest.mark.django_db
def test_wagtail_search_respects_locale_and_returns_published_content():
    root_page = Site.objects.get(is_default_site=True).root_page
    page = RegulationPage(
        title="Règlementation transport test",
        slug="reglementation-transport-test",
        intro="Contenu public à rechercher.",
        source_name="Autorité",
        source_url="https://example.test/texte",
    )
    root_page.add_child(instance=page)
    page.save_revision().publish()
    client = Client()

    french_response = client.get(
        "/api/v2/pages/",
        {"locale": "fr", "search": "Règlementation transport"},
    )
    arabic_response = client.get(
        "/api/v2/pages/",
        {"locale": "ar", "search": "Règlementation transport"},
    )

    assert french_response.status_code == 200
    assert any(item["title"] == page.title for item in french_response.json()["items"])
    assert arabic_response.status_code == 200
    assert arabic_response.json()["meta"]["total_count"] == 0


@pytest.mark.django_db
def test_public_pages_api_excludes_unpublished_drafts():
    root_page = Site.objects.get(is_default_site=True).root_page
    draft = StandardPage(
        title="Brouillon privé",
        slug="brouillon-prive",
        intro="Ce texte ne doit pas être public.",
        live=False,
    )
    root_page.add_child(instance=draft)
    draft.save_revision()

    response = Client().get(
        "/api/v2/pages/",
        {
            "type": "cms.StandardPage",
            "slug": draft.slug,
            "fields": "intro",
        },
    )

    assert response.status_code == 200
    assert response.json()["meta"]["total_count"] == 0
    assert response.json()["items"] == []
