from django.urls import path

from apps.users.views.create_user import CreateUserView
from apps.users.views.list_users import ListUsersView

app_name = "users"

urlpatterns = [
    path("", ListUsersView.as_view(), name="list-users"),
    path("create/", CreateUserView.as_view(), name="create-user"),
]
