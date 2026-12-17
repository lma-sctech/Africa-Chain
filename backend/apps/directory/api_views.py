from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import Prefetch, Q
from drf_spectacular.utils import (
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    extend_schema_view,
)
from rest_framework import mixins, status, viewsets
from rest_framework.generics import ListAPIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import PersonalMemberPermission, VerifiedMemberPermission
from apps.directory.api_serializers import (
    LEGACY_TAXONOMY_SLUGS,
    DirectoryClaimConflictSerializer,
    DirectoryClaimCreateSerializer,
    DirectoryClaimListResponseSerializer,
    DirectoryClaimSerializer,
    DirectoryCountrySerializer,
    DirectoryListingSerializer,
    DirectoryTaxonomySerializer,
)
from apps.directory.models import (
    DirectoryClaim,
    DirectoryListing,
    Organization,
)
from apps.taxonomy.models import Taxon, TaxonKind


class DirectoryPagination(PageNumberPagination):
    page_size = 24
    page_size_query_param = "page_size"
    max_page_size = 100


@extend_schema_view(
    list=extend_schema(
        parameters=[
            OpenApiParameter(
                "q",
                str,
                description="Recherche les noms, villes et pays des organisations.",
            ),
            OpenApiParameter("country", str, description="Filtre par code pays."),
            OpenApiParameter("taxonomy", str, description="Filtre par slug de taxonomie."),
            OpenApiParameter("term", str, description="Filtre par slug de terme."),
        ]
    )
)
class DirectoryListingViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = DirectoryListingSerializer
    permission_classes = [AllowAny]
    pagination_class = DirectoryPagination
    lookup_field = "organization__slug"
    lookup_url_kwarg = "slug"

    def get_queryset(self):
        if not settings.DIRECTORY_PUBLIC_LISTINGS_ENABLED:
            return DirectoryListing.objects.none()

        queryset = (
            DirectoryListing.objects.filter(
                status=DirectoryListing.Status.PUBLISHED,
                organization__verification_status=Organization.VerificationStatus.VERIFIED,
                organization__country__is_active=True,
            )
            .select_related("organization", "organization__country")
            .prefetch_related(
                Prefetch(
                    "organization__taxons",
                    queryset=Taxon.objects.filter(
                        is_active=True,
                        kind__is_active=True,
                    ),
                )
            )
        )

        query = self.request.query_params.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(organization__legal_name__icontains=query)
                | Q(organization__display_name__icontains=query)
                | Q(organization__city__icontains=query)
                | Q(public_description__icontains=query)
                | Q(organization__country__label_fr__icontains=query)
                | Q(organization__country__label_en__icontains=query)
                | Q(organization__country__label_ar__icontains=query)
            )

        country = self.request.query_params.get("country")
        if country:
            queryset = queryset.filter(organization__country__code__iexact=country)

        taxonomy = self.request.query_params.get("taxonomy")
        term = self.request.query_params.get("term")
        taxon_filters = {}
        if taxonomy:
            canonical_slugs = {
                legacy_slug: code for code, legacy_slug in LEGACY_TAXONOMY_SLUGS.items()
            }
            taxon_filters["organization__taxons__kind__code"] = canonical_slugs.get(
                taxonomy,
                taxonomy,
            )
        if term:
            taxon_filters["organization__taxons__slug"] = term
        if taxon_filters:
            taxon_filters["organization__taxons__is_active"] = True
            taxon_filters["organization__taxons__kind__is_active"] = True
            queryset = queryset.filter(**taxon_filters)

        return queryset.distinct().order_by("organization__legal_name")


class DirectoryCountryListView(ListAPIView):
    serializer_class = DirectoryCountrySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        if not settings.DIRECTORY_PUBLIC_LISTINGS_ENABLED:
            return Taxon.objects.none()

        return Taxon.objects.filter(
            kind__code="country",
            is_active=True,
            country_organizations__listing__status=DirectoryListing.Status.PUBLISHED,
            country_organizations__verification_status=Organization.VerificationStatus.VERIFIED,
        ).distinct()


class DirectoryTaxonomyListView(ListAPIView):
    serializer_class = DirectoryTaxonomySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        if not settings.DIRECTORY_PUBLIC_LISTINGS_ENABLED:
            return TaxonKind.objects.none()

        return TaxonKind.objects.filter(
            is_active=True,
            taxa__is_active=True,
            taxa__organizations__listing__status=DirectoryListing.Status.PUBLISHED,
            taxa__organizations__verification_status=Organization.VerificationStatus.VERIFIED,
            taxa__organizations__country__is_active=True,
        ).distinct()


class DirectoryClaimView(APIView):
    permission_classes = [PersonalMemberPermission]

    def feature_enabled(self) -> bool:
        return (
            settings.PUBLIC_ACCOUNTS_ENABLED
            and settings.DIRECTORY_PUBLIC_LISTINGS_ENABLED
            and settings.DIRECTORY_CLAIMS_ENABLED
        )

    @extend_schema(responses={200: DirectoryClaimListResponseSerializer})
    def get(self, request):
        if not self.feature_enabled():
            return Response(
                {"detail": "L’historique des demandes est temporairement indisponible."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        queryset = (
            DirectoryClaim.objects.filter(claimant=request.user)
            .select_related("organization")
            .order_by("-created_at", "-pk")
        )
        paginator = DirectoryPagination()
        page = paginator.paginate_queryset(queryset, request, view=self)
        data = DirectoryClaimSerializer(page, many=True).data
        return paginator.get_paginated_response(data)

    @staticmethod
    def conflict_response():
        return Response(
            {"detail": "Une demande est déjà en attente pour cette organisation."},
            status=status.HTTP_409_CONFLICT,
        )

    @extend_schema(
        request=DirectoryClaimCreateSerializer,
        responses={
            201: DirectoryClaimCreateSerializer,
            409: OpenApiResponse(
                response=DirectoryClaimConflictSerializer,
                description="A pending claim already exists.",
            ),
            503: OpenApiResponse(description="Claim submissions are disabled."),
        },
    )
    def post(self, request):
        if not self.feature_enabled():
            return Response(
                {"detail": "Les demandes de revendication sont temporairement désactivées."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        serializer = DirectoryClaimCreateSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        organization = serializer.validated_data["organization"]
        pending_claims = DirectoryClaim.objects.filter(
            claimant=request.user,
            organization=organization,
            status=DirectoryClaim.Status.PENDING,
        )
        if pending_claims.exists():
            return self.conflict_response()

        try:
            with transaction.atomic():
                claim = serializer.save()
        except IntegrityError:
            if pending_claims.exists():
                return self.conflict_response()
            raise
        return Response(
            DirectoryClaimCreateSerializer(claim).data,
            status=status.HTTP_201_CREATED,
        )

    def get_permissions(self):
        permission_class = (
            VerifiedMemberPermission if self.request.method == "POST" else PersonalMemberPermission
        )
        return [permission_class()]
