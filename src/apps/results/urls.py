from django.urls import path

from apps.results.views.create_student_standard import CreateStudentStandardView
from apps.results.views.create_user_result import CreateUserResultView
from apps.results.views.delete_student_standard import DeleteStudentStandardView
from apps.results.views.delete_user_result import DeleteUserResultView
from apps.results.views.list_student_standards import ListStudentStandardsView
from apps.results.views.list_user_results import ListUserResultsView
from apps.results.views.update_student_standard import UpdateStudentStandardView
from apps.results.views.update_user_result import UpdateUserResultView

app_name = "results"

urlpatterns = [
    path("", ListUserResultsView.as_view(), name="list-results"),
    path("create/", CreateUserResultView.as_view(), name="create-result"),
    path("update/", UpdateUserResultView.as_view(), name="update-result"),
    path("delete/", DeleteUserResultView.as_view(), name="delete-result"),
    path("standards/", ListStudentStandardsView.as_view(), name="list-standards"),
    path("standards/create/", CreateStudentStandardView.as_view(), name="create-standard"),
    path("standards/update/", UpdateStudentStandardView.as_view(), name="update-standard"),
    path("standards/delete/", DeleteStudentStandardView.as_view(), name="delete-standard"),
]
