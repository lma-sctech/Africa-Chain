from __future__ import annotations

import re

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


class TaxonKind(models.Model):
    code: models.SlugField = models.SlugField(max_length=80, unique=True)
    label_fr: models.CharField = models.CharField(max_length=160)
    label_en: models.CharField = models.CharField(max_length=160, blank=True)
    label_ar: models.CharField = models.CharField(max_length=160, blank=True)
    is_active: models.BooleanField = models.BooleanField(default=True)
    sort_order: models.PositiveIntegerField = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "label_fr"]

    def __str__(self) -> str:
        return self.label_fr

    def label_for(self, locale: str) -> str:
        if locale == "ar" and self.label_ar:
            return self.label_ar
        if locale == "en" and self.label_en:
            return self.label_en
        return self.label_fr


class Taxon(models.Model):
    kind: models.ForeignKey[TaxonKind, TaxonKind] = models.ForeignKey(
        TaxonKind,
        on_delete=models.PROTECT,
        related_name="taxa",
    )
    slug: models.SlugField = models.SlugField(max_length=80)
    code: models.CharField = models.CharField(max_length=8, blank=True)
    label_fr: models.CharField = models.CharField(max_length=160)
    label_en: models.CharField = models.CharField(max_length=160, blank=True)
    label_ar: models.CharField = models.CharField(max_length=160, blank=True)
    parent: models.ForeignKey[Taxon | None, Taxon | None] = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="children",
    )
    is_active: models.BooleanField = models.BooleanField(default=True)
    sort_order: models.PositiveIntegerField = models.PositiveIntegerField(default=0)
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)
    updated_at: models.DateTimeField = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["kind__sort_order", "sort_order", "slug"]
        constraints = [
            models.UniqueConstraint(
                fields=["kind", "slug"],
                name="taxonomy_taxon_kind_slug_uniq",
            ),
            models.UniqueConstraint(
                fields=["kind", "code"],
                condition=~Q(code=""),
                name="taxonomy_taxon_kind_code_uniq",
            ),
        ]
        indexes = [
            models.Index(
                fields=["kind", "is_active", "sort_order"],
                name="taxonomy_taxon_active_idx",
            ),
        ]

    def __str__(self) -> str:
        return self.label_fr

    def label_for(self, locale: str) -> str:
        if locale == "ar" and self.label_ar:
            return self.label_ar
        if locale == "en" and self.label_en:
            return self.label_en
        return self.label_fr

    def clean(self) -> None:
        errors: dict[str, str] = {}
        if self.kind_id and self.kind.code == "country":
            if not re.fullmatch(r"[A-Z]{2}", self.code):
                errors["code"] = "Un pays doit avoir un code ISO 3166-1 alpha-2 majuscule."
        parent = self.parent
        if parent is not None:
            if parent.kind_id != self.kind_id:
                errors["parent"] = "Le parent et le taxon doivent avoir la même catégorie."
            ancestor: Taxon | None = parent
            visited: set[int] = set()
            while ancestor is not None:
                if ancestor.pk == self.pk or ancestor.pk in visited:
                    errors["parent"] = "La hiérarchie des taxons ne peut pas contenir de cycle."
                    break
                visited.add(ancestor.pk)
                ancestor = ancestor.parent
        if errors:
            raise ValidationError(errors)
