from django.urls import path

from apps.gallery.views.create_snehmilan_asset import CreateSnehmilanAssetView
from apps.gallery.views.delete_public_folder import DeletePublicFolderView
from apps.gallery.views.delete_snehmilan_year import DeleteSnehmilanYearView
from apps.gallery.views.get_recent_public_folder_event import GetRecentPublicFolderEventView
from apps.gallery.views.get_recent_snehmilan_event import GetRecentSnehmilanEventView
from apps.gallery.views.list_public_folders import ListPublicFoldersView
from apps.gallery.views.list_recent_public_folders import ListRecentPublicFoldersView
from apps.gallery.views.list_snehmilan_images import ListSnehmilanImagesView
from apps.gallery.views.list_snehmilan_years import ListSnehmilanYearsView
from apps.gallery.views.sync_public_folders import SyncPublicFoldersView

app_name = "gallery"

urlpatterns = [
    path("public-folders/sync/", SyncPublicFoldersView.as_view(), name="sync-public-folders"),
    path("public-folders/", ListPublicFoldersView.as_view(), name="list-public-folders"),
    path("public-folders/recent/", ListRecentPublicFoldersView.as_view(), name="list-recent-public-folders"),
    path(
        "public-folders/recent-event/",
        GetRecentPublicFolderEventView.as_view(),
        name="recent-public-folder-event",
    ),
    path("public-folders/<int:id>/delete/", DeletePublicFolderView.as_view(), name="delete-public-folder"),
    path("snehmilan/years/", ListSnehmilanYearsView.as_view(), name="list-snehmilan-years"),
    path("snehmilan/images/", ListSnehmilanImagesView.as_view(), name="list-snehmilan-images"),
    path("snehmilan/assets/create/", CreateSnehmilanAssetView.as_view(), name="create-snehmilan-asset"),
    path("snehmilan/recent-event/", GetRecentSnehmilanEventView.as_view(), name="recent-snehmilan-event"),
    path("snehmilan/years/<int:id>/delete/", DeleteSnehmilanYearView.as_view(), name="delete-snehmilan-year"),
]
