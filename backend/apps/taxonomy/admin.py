from django.contrib import admin

from apps.taxonomy.models import Taxon, TaxonKind
from config.admin import directory_admin_site


@admin.register(TaxonKind, site=directory_admin_site)
class TaxonKindAdmin(admin.ModelAdmin):
    list_display = ["label_fr", "code", "is_active", "sort_order"]
    list_filter = ["is_active"]
    search_fields = ["code", "label_fr", "label_en", "label_ar"]
    ordering = ["sort_order", "label_fr"]

    def get_readonly_fields(self, request, obj=None):
        return ["code"] if obj else []


@admin.register(Taxon, site=directory_admin_site)
class TaxonAdmin(admin.ModelAdmin):
    list_display = ["label_fr", "kind", "slug", "code", "is_active", "sort_order"]
    list_filter = ["kind", "is_active"]
    search_fields = ["slug", "code", "label_fr", "label_en", "label_ar"]
    autocomplete_fields = ["kind", "parent"]
    ordering = ["kind__sort_order", "sort_order", "slug"]
