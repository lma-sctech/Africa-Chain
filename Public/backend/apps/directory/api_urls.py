from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.directory.api_views import (
    DirectoryClaimView,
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
    path("claims/", DirectoryClaimView.as_view(), name="directory-claims"),
]
