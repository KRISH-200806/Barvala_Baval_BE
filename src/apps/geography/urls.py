from django.urls import path

from apps.geography.views.list_areas import ListAreasView
from apps.geography.views.list_districts import ListDistrictsView
from apps.geography.views.list_sub_districts import ListSubDistrictsView
from apps.geography.views.load_geography_data import LoadGeographyDataView

app_name = "geography"

urlpatterns = [
    path("district/", ListDistrictsView.as_view(), name="list-districts"),
    path("sub-district/", ListSubDistrictsView.as_view(), name="list-sub-districts"),
    path("village/", ListAreasView.as_view(), name="list-areas"),
    path("village-data/", LoadGeographyDataView.as_view(), name="load-geography-data"),
]
