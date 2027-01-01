from django.contrib.contenttypes.models import ContentType
from django.db.models import F, Q
from django.utils import timezone
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.response import Response
from wagtail.api.v2.filters import OrderingFilter
from wagtail.api.v2.utils import BadRequestError
from wagtail.api.v2.views import PagesAPIViewSet
from wagtail_headless_preview.models import PagePreview

from apps.cms.api_filters import TAXON_FILTERS, TaxonFilterBackend


class PublicPageOrderingFilter(OrderingFilter):
    def filter_queryset(self, request, queryset, view):
        queryset = super().filter_queryset(request, queryset, view)
        if queryset.model._meta.label_lower == "cms.eventpage":
            upcoming = request.GET.get("upcoming")
            if upcoming not in {None, "true", "false"}:
                raise BadRequestError("The 'upcoming' parameter must be 'true' or 'false'.")
            if upcoming == "true":
                queryset = queryset.filter(
                    Q(starts_at__gte=timezone.now()) | Q(starts_at__isnull=True)
                )
            if request.GET.get("order") == "starts_at":
                return queryset.order_by(F("starts_at").asc(nulls_last=True), "pk")
        if (
            request.GET.get("order") == "-issue_date"
            and queryset.model._meta.label_lower == "cms.regulationpage"
        ):
            return queryset.order_by(F("issue_date").desc(nulls_last=True), "-pk")
        return queryset


class PublicPagesAPIViewSet(PagesAPIViewSet):
    filter_backends = [
        PublicPageOrderingFilter if backend is OrderingFilter else backend
        for backend in PagesAPIViewSet.filter_backends
    ] + [TaxonFilterBackend]
    known_query_parameters = PagesAPIViewSet.known_query_parameters.union(
        TAXON_FILTERS,
        ["upcoming"],
    )


class PagePreviewAPIViewSet(PagesAPIViewSet):
    known_query_parameters = PagesAPIViewSet.known_query_parameters.union(["content_type", "token"])

    def listing_view(self, request):
        self.action = "detail_view"
        return self.detail_view(request, 0)

    def detail_view(self, request, pk):
        page = self.get_object()
        serializer = self.get_serializer(page)
        return Response(serializer.data)

    def get_object(self):
        content_type_param = self.request.GET.get("content_type")
        token = self.request.GET.get("token")
        if not content_type_param or not token:
            raise ValidationError({"detail": "Both content_type and token are required."})

        try:
            app_label, model = content_type_param.split(".", maxsplit=1)
            content_type = ContentType.objects.get(
                app_label=app_label,
                model=model,
            )
            preview = PagePreview.objects.get(
                content_type=content_type,
                token=token,
            )
        except (ValueError, ContentType.DoesNotExist, PagePreview.DoesNotExist) as exc:
            raise NotFound("Invalid page preview.") from exc

        page = preview.as_page()
        if not page.pk:
            page.pk = 0
        return page
