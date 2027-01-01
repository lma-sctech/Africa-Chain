from django.conf import settings
from django.conf.urls.static import static
from django.http import JsonResponse
from django.urls import include, path
from django.views.generic.base import RedirectView
from drf_spectacular.views import SpectacularAPIView
from wagtail import urls as wagtail_urls
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.api.v2.router import WagtailAPIRouter

from config.api import PagePreviewAPIViewSet, PublicPagesAPIViewSet
from config.admin import directory_admin_site

api_router = WagtailAPIRouter("wagtailapi")
api_router.register_endpoint("pages", PublicPagesAPIViewSet)
api_router.register_endpoint("page_preview", PagePreviewAPIViewSet)


def health(request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("health/", health, name="health"),
    path("admin/", directory_admin_site.urls),
    path("cms/", include(wagtailadmin_urls)),
    path("api/v1/directory/", include("apps.directory.api_urls")),
    path("api/v1/accounts/", include("apps.accounts.api_urls")),
    path("api/v1/taxonomy/", include("apps.taxonomy.api_urls")),
    path("api/v2/", api_router.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "",
        RedirectView.as_view(url=settings.FRONTEND_BASE_URL, permanent=False),
    ),
    path("", include(wagtail_urls)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
