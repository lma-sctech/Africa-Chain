from rest_framework import serializers

from apps.taxonomy.models import Taxon


class PageTaxonSerializer(serializers.ModelSerializer):
    kind = serializers.CharField(source="kind.code")
    label = serializers.SerializerMethodField()

    class Meta:
        model = Taxon
        fields = ["kind", "slug", "code", "label"]

    def get_label(self, taxon: Taxon) -> str:
        request = self.context.get("request")
        locale = request.query_params.get("locale", "fr") if request else "fr"
        return taxon.label_for(locale)
