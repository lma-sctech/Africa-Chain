from django.urls import path

from apps.taxonomy.api_views import TaxonKindListView, TaxonListView

urlpatterns = [
    path("kinds/", TaxonKindListView.as_view(), name="taxonomy-kinds"),
    path("taxa/", TaxonListView.as_view(), name="taxonomy-taxa"),
]
