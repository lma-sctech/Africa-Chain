from rest_framework import serializers

from apps.taxonomy.models import Taxon, TaxonKind


class TaxonKindSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaxonKind
        fields = ["code", "label_fr", "label_en", "label_ar", "sort_order"]


class TaxonSerializer(serializers.ModelSerializer):
    kind = serializers.CharField(source="kind.code")
    kind_label = serializers.SerializerMethodField()
    label = serializers.SerializerMethodField()

    class Meta:
        model = Taxon
        fields = [
            "kind",
            "kind_label",
            "slug",
            "code",
            "label",
            "label_fr",
            "label_en",
            "label_ar",
        ]

    def get_kind_label(self, taxon: Taxon) -> str:
        return taxon.kind.label_for(self.context["locale"])

    def get_label(self, taxon: Taxon) -> str:
        return taxon.label_for(self.context["locale"])
