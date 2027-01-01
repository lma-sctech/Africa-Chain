from django.contrib import admin
from django.http import HttpRequest

from apps.cms.access_roles import DIRECTORY_REVIEWER_GROUP_NAME


class DirectoryAdminSite(admin.AdminSite):
    site_header = "Africa-Chain — Administration de l’annuaire"
    site_title = "Africa-Chain"
    index_title = "Gestion de l’annuaire"

    def has_permission(self, request: HttpRequest) -> bool:
        user = request.user
        if not user.is_active:
            return False
        return user.is_superuser or (
            user.is_staff and user.groups.filter(name=DIRECTORY_REVIEWER_GROUP_NAME).exists()
        )


directory_admin_site = DirectoryAdminSite(name="directory_admin")
