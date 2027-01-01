from __future__ import annotations

from typing import TYPE_CHECKING

from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _
from modelcluster.fields import ParentalManyToManyField
from wagtail.admin.panels import FieldPanel, ObjectList, TabbedInterface
from wagtail.api import APIField
from wagtail.images import get_image_model_string
from wagtail.images.api.fields import ImageRenditionField
from wagtail.models import Page
from wagtail.search import index
from wagtail_headless_preview.models import HeadlessMixin

from apps.cms.api_serializers import PageTaxonSerializer

if TYPE_CHECKING:
    from wagtail.images.models import AbstractImage
    from wagtail.models import PageManager


class ThemeClassifiedPageMixin(models.Model):
    themes: models.ManyToManyField = ParentalManyToManyField(
        "taxonomy.Taxon",
        blank=True,
        related_name="+",
        limit_choices_to={"kind__code": "theme"},
    )

    class Meta:
        abstract = True

    def __str__(self) -> str:
        return super().__str__()


class ClassifiedPageMixin(ThemeClassifiedPageMixin):
    sectors: models.ManyToManyField = ParentalManyToManyField(
        "taxonomy.Taxon",
        blank=True,
        related_name="+",
        limit_choices_to={"kind__code": "sector"},
    )
    modes: models.ManyToManyField = ParentalManyToManyField(
        "taxonomy.Taxon",
        blank=True,
        related_name="+",
        limit_choices_to={"kind__code": "mode"},
    )
    countries: models.ManyToManyField = ParentalManyToManyField(
        "taxonomy.Taxon",
        blank=True,
        related_name="+",
        limit_choices_to={"kind__code": "country"},
    )
    audiences: models.ManyToManyField = ParentalManyToManyField(
        "taxonomy.Taxon",
        blank=True,
        related_name="+",
        limit_choices_to={"kind__code": "persona"},
    )

    class Meta:
        abstract = True


def _classified_edit_handler(content_panels, classification_panels):
    return TabbedInterface(
        [
            ObjectList(content_panels, heading=_("Contenu")),
            ObjectList(classification_panels, heading=_("Classification")),
        ]
    )


class StandardPage(HeadlessMixin, Page):
    intro: models.TextField = models.TextField(blank=True)

    content_panels = Page.content_panels + [FieldPanel("intro")]
    api_fields = [
        APIField("intro"),
    ]


class RegulationPage(ClassifiedPageMixin, HeadlessMixin, Page):
    if TYPE_CHECKING:
        objects: PageManager[RegulationPage]  # type: ignore[misc]  # Wagtail injects this manager.

    intro: models.TextField = models.TextField(blank=True)
    source_name: models.CharField = models.CharField(max_length=255)
    source_url: models.URLField = models.URLField()
    issue_date: models.DateField = models.DateField(blank=True, null=True)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        FieldPanel("source_name"),
        FieldPanel("source_url"),
        FieldPanel("issue_date"),
    ]
    classification_panels = [
        FieldPanel("themes"),
        FieldPanel("sectors"),
        FieldPanel("modes"),
        FieldPanel("countries"),
        FieldPanel("audiences"),
    ]
    edit_handler = _classified_edit_handler(content_panels, classification_panels)
    api_fields = [
        APIField("intro"),
        APIField("source_name"),
        APIField("source_url"),
        APIField("issue_date"),
        APIField("themes", serializer=PageTaxonSerializer(many=True)),
        APIField("sectors", serializer=PageTaxonSerializer(many=True)),
        APIField("modes", serializer=PageTaxonSerializer(many=True)),
        APIField("countries", serializer=PageTaxonSerializer(many=True)),
        APIField("audiences", serializer=PageTaxonSerializer(many=True)),
    ]
    search_fields = Page.search_fields + [
        index.SearchField("intro"),
        index.SearchField("source_name"),
    ]


class ResourcePage(ClassifiedPageMixin, HeadlessMixin, Page):
    if TYPE_CHECKING:
        objects: PageManager[ResourcePage]  # type: ignore[misc]  # Wagtail injects this manager.

    class ResourceType(models.TextChoices):
        GUIDE = "guide", "Guide"
        TEMPLATE = "template", "Modèle de document"
        REPORT = "report", "Étude ou rapport"

    intro: models.TextField = models.TextField(blank=True)
    resource_type: models.CharField = models.CharField(
        choices=ResourceType.choices,
        max_length=20,
    )
    resource_url: models.URLField = models.URLField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        FieldPanel("resource_type"),
        FieldPanel("resource_url"),
    ]
    classification_panels = [
        FieldPanel("themes"),
        FieldPanel("sectors"),
        FieldPanel("modes"),
        FieldPanel("countries"),
        FieldPanel("audiences"),
    ]
    edit_handler = _classified_edit_handler(content_panels, classification_panels)
    api_fields = [
        APIField("intro"),
        APIField("resource_type"),
        APIField("resource_url"),
        APIField("themes", serializer=PageTaxonSerializer(many=True)),
        APIField("sectors", serializer=PageTaxonSerializer(many=True)),
        APIField("modes", serializer=PageTaxonSerializer(many=True)),
        APIField("countries", serializer=PageTaxonSerializer(many=True)),
        APIField("audiences", serializer=PageTaxonSerializer(many=True)),
    ]
    search_fields = Page.search_fields + [index.SearchField("intro")]


class GlossaryPage(ThemeClassifiedPageMixin, HeadlessMixin, Page):
    if TYPE_CHECKING:
        objects: PageManager[GlossaryPage]  # type: ignore[misc]  # Wagtail injects this manager.

    intro: models.TextField = models.TextField(blank=True)
    definition: models.TextField = models.TextField()

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        FieldPanel("definition"),
    ]
    classification_panels = [FieldPanel("themes")]
    edit_handler = _classified_edit_handler(content_panels, classification_panels)
    api_fields = [
        APIField("intro"),
        APIField("definition"),
        APIField("themes", serializer=PageTaxonSerializer(many=True)),
    ]
    search_fields = Page.search_fields + [
        index.SearchField("intro"),
        index.SearchField("definition"),
    ]


class EventPage(ClassifiedPageMixin, HeadlessMixin, Page):
    if TYPE_CHECKING:
        objects: PageManager[EventPage]  # type: ignore[misc]  # Wagtail injects this manager.

    intro: models.TextField = models.TextField(blank=True)
    starts_at: models.DateTimeField = models.DateTimeField(blank=True, null=True)
    ends_at: models.DateTimeField = models.DateTimeField(blank=True, null=True)
    location: models.CharField = models.CharField(max_length=255, blank=True)
    registration_url: models.URLField = models.URLField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        FieldPanel("starts_at"),
        FieldPanel("ends_at"),
        FieldPanel("location"),
        FieldPanel("registration_url"),
    ]
    classification_panels = [
        FieldPanel("themes"),
        FieldPanel("sectors"),
        FieldPanel("modes"),
        FieldPanel("countries"),
        FieldPanel("audiences"),
    ]
    edit_handler = _classified_edit_handler(content_panels, classification_panels)
    api_fields = [
        APIField("intro"),
        APIField("starts_at"),
        APIField("ends_at"),
        APIField("location"),
        APIField("registration_url"),
        APIField("themes", serializer=PageTaxonSerializer(many=True)),
        APIField("sectors", serializer=PageTaxonSerializer(many=True)),
        APIField("modes", serializer=PageTaxonSerializer(many=True)),
        APIField("countries", serializer=PageTaxonSerializer(many=True)),
        APIField("audiences", serializer=PageTaxonSerializer(many=True)),
    ]
    search_fields = Page.search_fields + [index.SearchField("intro"), index.SearchField("location")]


class NewsPage(ClassifiedPageMixin, HeadlessMixin, Page):
    if TYPE_CHECKING:
        objects: PageManager[NewsPage]  # type: ignore[misc]  # Wagtail injects this manager.

    intro: models.TextField = models.TextField(verbose_name=_("Résumé"))
    body: models.TextField = models.TextField(verbose_name=_("Texte de l’actualité"))
    source_name: models.CharField = models.CharField(
        max_length=255,
        verbose_name=_("Nom de la source"),
    )
    source_url: models.URLField = models.URLField(verbose_name=_("Lien de la source"))
    issue_date: models.DateField = models.DateField(
        blank=True,
        null=True,
        verbose_name=_("Date de publication de la source"),
    )
    cover_image: models.ForeignKey[
        AbstractImage | None,
        AbstractImage | None,
    ] = models.ForeignKey(
        get_image_model_string(),
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name=_("Image de couverture"),
    )
    cover_image_alt: models.CharField = models.CharField(
        blank=True,
        max_length=255,
        verbose_name=_("Texte alternatif"),
    )
    cover_image_credit: models.CharField = models.CharField(
        blank=True,
        max_length=255,
        verbose_name=_("Crédit de l’image"),
    )

    parent_page_types = ["cms.StandardPage"]
    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        FieldPanel("body"),
        FieldPanel("source_name"),
        FieldPanel("source_url"),
        FieldPanel("issue_date"),
        FieldPanel("cover_image"),
        FieldPanel("cover_image_alt"),
        FieldPanel("cover_image_credit"),
    ]
    classification_panels = [
        FieldPanel("themes"),
        FieldPanel("sectors"),
        FieldPanel("modes"),
        FieldPanel("countries"),
        FieldPanel("audiences"),
    ]
    edit_handler = _classified_edit_handler(content_panels, classification_panels)
    api_fields = [
        APIField("intro"),
        APIField("body"),
        APIField("source_name"),
        APIField("source_url"),
        APIField("issue_date"),
        APIField(
            "cover_image_rendition",
            serializer=ImageRenditionField("fill-1200x675", source="cover_image"),
        ),
        APIField("cover_image_alt"),
        APIField("cover_image_credit"),
        APIField("themes", serializer=PageTaxonSerializer(many=True)),
        APIField("sectors", serializer=PageTaxonSerializer(many=True)),
        APIField("modes", serializer=PageTaxonSerializer(many=True)),
        APIField("countries", serializer=PageTaxonSerializer(many=True)),
        APIField("audiences", serializer=PageTaxonSerializer(many=True)),
    ]
    search_fields = Page.search_fields + [
        index.SearchField("intro"),
        index.SearchField("body"),
        index.SearchField("source_name"),
    ]

    def clean(self):
        super().clean()
        if self.cover_image and not self.cover_image_alt.strip():
            raise ValidationError(
                {"cover_image_alt": _("Renseignez le texte alternatif de l’image.")}
            )
