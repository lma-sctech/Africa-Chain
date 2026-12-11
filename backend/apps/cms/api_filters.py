from django.core.exceptions import FieldDoesNotExist
from django.db.models import QuerySet
from wagtail.api.v2.utils import BadRequestError
from wagtail.models import Page

TAXON_FILTERS = {
    "theme": ("themes", "theme", "slug"),
    "sector": ("sectors", "sector", "slug"),
    "mode": ("modes", "mode", "slug"),
    "country": ("countries", "country", "code"),
    "audience": ("audiences", "persona", "slug"),
}


class TaxonFilterBackend:
    def filter_queryset(self, request, queryset: QuerySet, view) -> QuerySet:
        filters = {
            parameter: request.GET.get(parameter)
            for parameter in TAXON_FILTERS
            if request.GET.get(parameter)
        }
        if not filters:
            return queryset

        if queryset.model is Page:
            raise BadRequestError("Taxon filters require a single page type.")

        for parameter, value in filters.items():
            field_name, kind_code, value_field = TAXON_FILTERS[parameter]
            try:
                queryset.model._meta.get_field(field_name)
            except FieldDoesNotExist as exc:
                raise BadRequestError(
                    f"The page type does not support the '{parameter}' taxon filter."
                ) from exc
            queryset = queryset.filter(
                **{
                    f"{field_name}__kind__code": kind_code,
                    f"{field_name}__{value_field}__iexact": value,
                }
            )
        return queryset.distinct()
