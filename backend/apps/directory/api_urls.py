from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.directory.api_views import (
    DirectoryClaimCreateView,
    DirectoryCountryListView,
    DirectoryListingViewSet,
    DirectoryTaxonomyListView,
)

router = DefaultRouter()
router.register("organizations", DirectoryListingViewSet, basename="directory-organization")

urlpatterns = [
    path("", include(router.urls)),
    path("countries/", DirectoryCountryListView.as_view(), name="directory-countries"),
    path("taxonomies/", DirectoryTaxonomyListView.as_view(), name="directory-taxonomies"),
    path("claims/", DirectoryClaimCreateView.as_view(), name="directory-claim-create"),
]
