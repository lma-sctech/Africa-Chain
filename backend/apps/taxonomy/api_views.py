from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny

from apps.taxonomy.api_serializers import TaxonKindSerializer, TaxonSerializer
from apps.taxonomy.models import Taxon, TaxonKind

SUPPORTED_LOCALES = {"fr", "en", "ar"}


class TaxonomyPagination(PageNumberPagination):
    page_size = 50
    page_size_query_param = "page_size"
    max_page_size = 100


def requested_locale(request) -> str:
    locale = request.query_params.get("locale")
    if locale:
        if locale not in SUPPORTED_LOCALES:
            raise ValidationError({"locale": "La langue doit être fr, en ou ar."})
        return locale

    for language in request.headers.get("Accept-Language", "").split(","):
        candidate = language.split(";", maxsplit=1)[0].strip().split("-", maxsplit=1)[0]
        if candidate in SUPPORTED_LOCALES:
            return candidate
    return "fr"


class TaxonKindListView(ListAPIView):
    serializer_class = TaxonKindSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return TaxonKind.objects.filter(is_active=True)


class TaxonListView(ListAPIView):
    serializer_class = TaxonSerializer
    permission_classes = [AllowAny]
    pagination_class = TaxonomyPagination

    def get_queryset(self):
        queryset = Taxon.objects.select_related("kind").filter(kind__is_active=True)
        kind = self.request.query_params.get("kind")
        if kind:
            queryset = queryset.filter(kind__code=kind)

        active = self.request.query_params.get("active", "true").lower()
        if active in {"true", "1"}:
            queryset = queryset.filter(is_active=True, kind__is_active=True)
        elif active in {"false", "0"}:
            queryset = queryset.filter(is_active=False)
        else:
            raise ValidationError({"active": "La valeur doit être true ou false."})
        return queryset

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["locale"] = requested_locale(self.request)
        return context
