from __future__ import annotations

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.db.models import Q


class DirectoryCountry(models.Model):
    code: models.CharField = models.CharField(
        max_length=2,
        unique=True,
        validators=[RegexValidator(r"^[A-Z]{2}$")],
    )
    label_fr: models.CharField = models.CharField(max_length=150)
    label_en: models.CharField = models.CharField(max_length=150, blank=True)
    label_ar: models.CharField = models.CharField(max_length=150, blank=True)
    is_active: models.BooleanField = models.BooleanField(default=True)

    class Meta:
        ordering = ["label_fr"]

    def __str__(self) -> str:
        return self.label_fr


class DirectoryTaxonomy(models.Model):
    slug: models.SlugField = models.SlugField(unique=True)
    label_fr: models.CharField = models.CharField(max_length=150)
    label_en: models.CharField = models.CharField(max_length=150, blank=True)
    label_ar: models.CharField = models.CharField(max_length=150, blank=True)
    is_active: models.BooleanField = models.BooleanField(default=True)
    sort_order: models.PositiveIntegerField = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "label_fr"]

    def __str__(self) -> str:
        return self.label_fr


class DirectoryTerm(models.Model):
    taxonomy: models.ForeignKey = models.ForeignKey(
        DirectoryTaxonomy,
        on_delete=models.CASCADE,
        related_name="terms",
    )
    slug: models.SlugField = models.SlugField()
    label_fr: models.CharField = models.CharField(max_length=150)
    label_en: models.CharField = models.CharField(max_length=150, blank=True)
    label_ar: models.CharField = models.CharField(max_length=150, blank=True)
    is_active: models.BooleanField = models.BooleanField(default=True)
    sort_order: models.PositiveIntegerField = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "label_fr"]
        constraints = [
            models.UniqueConstraint(
                fields=["taxonomy", "slug"],
                name="directory_term_taxonomy_slug_uniq",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.taxonomy}: {self.label_fr}"


class Organization(models.Model):
    class VerificationStatus(models.TextChoices):
        UNVERIFIED = "unverified", "Non vérifiée"
        VERIFIED = "verified", "Vérifiée"
        NEEDS_REVIEW = "needs_review", "À examiner"

    legal_name: models.CharField = models.CharField(max_length=255)
    slug: models.SlugField = models.SlugField(unique=True)
    display_name: models.CharField = models.CharField(max_length=255, blank=True)
    city: models.CharField = models.CharField(max_length=150, blank=True)
    legacy_country: models.ForeignKey[
        DirectoryCountry | None,
        DirectoryCountry | None,
    ] = models.ForeignKey(
        DirectoryCountry,
        on_delete=models.PROTECT,
        related_name="organizations",
        blank=True,
        null=True,
    )
    country: models.ForeignKey = models.ForeignKey(
        "taxonomy.Taxon",
        on_delete=models.PROTECT,
        related_name="country_organizations",
    )
    website: models.URLField = models.URLField(blank=True)
    description: models.TextField = models.TextField(blank=True)
    legacy_taxons: models.ManyToManyField = models.ManyToManyField(
        DirectoryTerm,
        blank=True,
        related_name="organizations",
    )
    taxons: models.ManyToManyField = models.ManyToManyField(
        "taxonomy.Taxon",
        blank=True,
        related_name="organizations",
    )
    source_name: models.CharField = models.CharField(max_length=255, blank=True)
    source_url: models.URLField = models.URLField(blank=True)
    collected_at: models.DateTimeField = models.DateTimeField(blank=True, null=True)
    verification_status: models.CharField = models.CharField(
        choices=VerificationStatus.choices,
        default=VerificationStatus.UNVERIFIED,
        max_length=20,
    )
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)
    updated_at: models.DateTimeField = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["legal_name"]

    def __str__(self) -> str:
        return self.display_name or self.legal_name


class DirectoryListing(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Brouillon"
        PUBLISHED = "published", "Publiée"
        WITHDRAWN = "withdrawn", "Retirée"

    organization: models.OneToOneField = models.OneToOneField(
        Organization,
        on_delete=models.CASCADE,
        related_name="listing",
    )
    public_description: models.TextField = models.TextField(blank=True)
    status: models.CharField = models.CharField(
        choices=Status.choices,
        default=Status.DRAFT,
        max_length=20,
    )
    published_at: models.DateTimeField = models.DateTimeField(blank=True, null=True)
    updated_at: models.DateTimeField = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["organization__legal_name"]

    def __str__(self) -> str:
        return str(self.organization)

    def save(self, *args, **kwargs) -> None:
        self.full_clean()
        super().save(*args, **kwargs)

    def clean(self) -> None:
        if (
            self.status == self.Status.PUBLISHED
            and self.organization_id
            and self.organization.verification_status != Organization.VerificationStatus.VERIFIED
        ):
            raise ValidationError(
                {"status": "Une organisation doit être vérifiée avant publication."}
            )


class DirectoryClaim(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        APPROVED = "approved", "Approuvée"
        REJECTED = "rejected", "Refusée"

    organization: models.ForeignKey = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="claims",
    )
    claimant: models.ForeignKey = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="directory_claims",
    )
    evidence_url: models.URLField = models.URLField(blank=True)
    message: models.CharField = models.CharField(max_length=2000, blank=True)
    status: models.CharField = models.CharField(
        choices=Status.choices,
        default=Status.PENDING,
        max_length=20,
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="reviewed_directory_claims",
        blank=True,
        null=True,
    )
    review_notes: models.CharField = models.CharField(max_length=2000, blank=True)
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)
    decided_at: models.DateTimeField = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["claimant", "organization"],
                condition=Q(status="pending"),
                name="directory_claim_one_pending_per_user_org",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.organization} — {self.get_status_display()}"
