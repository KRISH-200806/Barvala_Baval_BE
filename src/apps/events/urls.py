from django.urls import path

from apps.events.views.create_announcement import CreateAnnouncementView
from apps.events.views.create_function_schedule import CreateFunctionScheduleView
from apps.events.views.create_gallery import CreateGalleryView
from apps.events.views.create_notification import CreateNotificationView
from apps.events.views.delete_announcement import DeleteAnnouncementView
from apps.events.views.delete_function_schedule import DeleteFunctionScheduleView
from apps.events.views.delete_gallery import DeleteGalleryView
from apps.events.views.delete_notification import DeleteNotificationView
from apps.events.views.get_announcement_by_id import GetAnnouncementByIdView
from apps.events.views.list_announcements import ListAnnouncementsView
from apps.events.views.list_function_schedules import ListFunctionSchedulesView
from apps.events.views.list_galleries import ListGalleriesView
from apps.events.views.list_notifications import ListNotificationsView
from apps.events.views.update_announcement import UpdateAnnouncementView
from apps.events.views.update_function_schedule import UpdateFunctionScheduleView
from apps.events.views.update_gallery import UpdateGalleryView
from apps.events.views.update_notification import UpdateNotificationView

app_name = "events"

urlpatterns = [
    path("function-schedules/", ListFunctionSchedulesView.as_view(), name="list-function-schedules"),
    path("function-schedules/create/", CreateFunctionScheduleView.as_view(), name="create-function-schedule"),
    path("function-schedules/<int:id>/", UpdateFunctionScheduleView.as_view(), name="update-function-schedule"),
    path(
        "function-schedules/<int:id>/delete/",
        DeleteFunctionScheduleView.as_view(),
        name="delete-function-schedule",
    ),
    path("galleries/", ListGalleriesView.as_view(), name="list-galleries"),
    path("galleries/create/", CreateGalleryView.as_view(), name="create-gallery"),
    path("galleries/<int:id>/", UpdateGalleryView.as_view(), name="update-gallery"),
    path("galleries/<int:id>/delete/", DeleteGalleryView.as_view(), name="delete-gallery"),
    path("notifications/", ListNotificationsView.as_view(), name="list-notifications"),
    path("notifications/create/", CreateNotificationView.as_view(), name="create-notification"),
    path("notifications/<int:id>/", UpdateNotificationView.as_view(), name="update-notification"),
    path("notifications/<int:id>/delete/", DeleteNotificationView.as_view(), name="delete-notification"),
    path("announcements/", ListAnnouncementsView.as_view(), name="list-announcements"),
    path("announcements/create/", CreateAnnouncementView.as_view(), name="create-announcement"),
    path("announcements/<int:id>/", UpdateAnnouncementView.as_view(), name="update-announcement"),
    path("announcements/<int:id>/delete/", DeleteAnnouncementView.as_view(), name="delete-announcement"),
    path("announcements/<int:id>/detail/", GetAnnouncementByIdView.as_view(), name="announcement-detail"),
]
