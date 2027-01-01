from django.contrib import admin
from django.utils import timezone

from apps.directory.models import (
    DirectoryClaim,
    DirectoryListing,
    Organization,
)
from config.admin import directory_admin_site


@admin.register(Organization, site=directory_admin_site)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ["legal_name", "country", "city", "verification_status"]
    list_filter = ["country", "verification_status"]
    search_fields = ["legal_name", "display_name", "city"]
    prepopulated_fields = {"slug": ("legal_name",)}
    filter_horizontal = ["taxons"]


@admin.register(DirectoryListing, site=directory_admin_site)
class DirectoryListingAdmin(admin.ModelAdmin):
    list_display = ["organization", "status", "published_at", "updated_at"]
    list_filter = ["status"]
    search_fields = ["organization__legal_name", "organization__display_name"]
    autocomplete_fields = ["organization"]

    def save_model(self, request, obj, form, change):
        if obj.status == DirectoryListing.Status.PUBLISHED and obj.published_at is None:
            obj.published_at = timezone.now()
        super().save_model(request, obj, form, change)


@admin.register(DirectoryClaim, site=directory_admin_site)
class DirectoryClaimAdmin(admin.ModelAdmin):
    list_display = ["organization", "claimant", "status", "created_at", "decided_at"]
    list_filter = ["status"]
    search_fields = ["organization__legal_name", "claimant__email"]
    readonly_fields = [
        "organization",
        "claimant",
        "evidence_url",
        "message",
        "created_at",
        "decided_at",
        "reviewed_by",
    ]

    def save_model(self, request, obj, form, change):
        if change and obj.status != form.initial.get("status"):
            obj.reviewed_by = request.user
            obj.decided_at = (
                timezone.now()
                if obj.status in (DirectoryClaim.Status.APPROVED, DirectoryClaim.Status.REJECTED)
                else None
            )
        super().save_model(request, obj, form, change)
