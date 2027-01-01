from typing import TypedDict, cast

from rest_framework import serializers

from apps.directory.models import (
    DirectoryClaim,
    DirectoryListing,
    Organization,
)
from apps.taxonomy.models import Taxon, TaxonKind

LEGACY_TAXONOMY_SLUGS = {"actor_type": "type-acteur"}


class DirectoryTermData(TypedDict):
    slug: str
    label_fr: str
    label_en: str
    label_ar: str


class DirectoryCountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Taxon
        fields = ["code", "label_fr", "label_en", "label_ar"]


class DirectoryTermSerializer(serializers.ModelSerializer):
    class Meta:
        model = Taxon
        fields = ["slug", "label_fr", "label_en", "label_ar"]


class DirectoryTaxonomySerializer(serializers.ModelSerializer):
    slug = serializers.SerializerMethodField()
    terms = serializers.SerializerMethodField()

    class Meta:
        model = TaxonKind
        fields = ["slug", "label_fr", "label_en", "label_ar", "terms"]

    def get_slug(self, taxonomy: TaxonKind) -> str:
        return LEGACY_TAXONOMY_SLUGS.get(taxonomy.code, taxonomy.code)

    def get_terms(self, taxonomy: TaxonKind) -> list[DirectoryTermData]:
        return list(
            taxonomy.taxa.filter(
                is_active=True,
                organizations__listing__status=DirectoryListing.Status.PUBLISHED,
                organizations__verification_status=Organization.VerificationStatus.VERIFIED,
                organizations__country__is_active=True,
            )
            .distinct()
            .values("slug", "label_fr", "label_en", "label_ar")
        )


class DirectoryListingSerializer(serializers.ModelSerializer):
    legal_name = serializers.CharField(source="organization.legal_name")
    display_name = serializers.CharField(source="organization.display_name")
    slug = serializers.SlugField(source="organization.slug")
    city = serializers.CharField(source="organization.city")
    country = DirectoryCountrySerializer(source="organization.country")
    website = serializers.URLField(source="organization.website", allow_blank=True)
    taxons = DirectoryTermSerializer(source="organization.taxons", many=True)
    source_name = serializers.CharField(source="organization.source_name")
    source_url = serializers.URLField(source="organization.source_url", allow_blank=True)
    collected_at = serializers.DateTimeField(
        source="organization.collected_at",
        allow_null=True,
    )
    is_verified = serializers.SerializerMethodField()

    class Meta:
        model = DirectoryListing
        fields = [
            "legal_name",
            "display_name",
            "slug",
            "city",
            "country",
            "website",
            "taxons",
            "source_name",
            "source_url",
            "collected_at",
            "is_verified",
            "public_description",
            "published_at",
            "updated_at",
        ]

    def get_is_verified(self, listing: DirectoryListing) -> bool:
        return listing.organization.verification_status == Organization.VerificationStatus.VERIFIED


class DirectoryClaimCreateSerializer(serializers.ModelSerializer):
    organization = serializers.SlugRelatedField(
        queryset=Organization.objects.filter(
            listing__status=DirectoryListing.Status.PUBLISHED,
            verification_status=Organization.VerificationStatus.VERIFIED,
            country__is_active=True,
        ),
        slug_field="slug",
    )

    class Meta:
        model = DirectoryClaim
        fields = ["organization", "evidence_url", "message"]

    def create(self, validated_data: dict[str, object]) -> DirectoryClaim:
        request = self.context["request"]
        return DirectoryClaim.objects.create(claimant=request.user, **validated_data)


class DirectoryClaimSerializer(serializers.ModelSerializer):
    organization_slug = serializers.SlugField(source="organization.slug", read_only=True)
    organization_name = serializers.SerializerMethodField()

    class Meta:
        model = DirectoryClaim
        fields = [
            "id",
            "organization_slug",
            "organization_name",
            "evidence_url",
            "message",
            "status",
            "created_at",
            "decided_at",
        ]
        read_only_fields = fields

    def get_organization_name(self, claim: DirectoryClaim) -> str:
        organization = cast(Organization, claim.organization)
        return organization.display_name or organization.legal_name


class DirectoryClaimListResponseSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)
    results = DirectoryClaimSerializer(many=True)


class DirectoryClaimConflictSerializer(serializers.Serializer):
    detail = serializers.CharField()
