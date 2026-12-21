from django.urls import path

from apps.business.views.approve_decline_business import ApproveDeclineBusinessView
from apps.business.views.create_business import CreateBusinessView
from apps.business.views.delete_business import DeleteBusinessView
from apps.business.views.list_business_advertisements import ListBusinessAdvertisementsView
from apps.business.views.list_business_reports import ListBusinessReportsView
from apps.business.views.list_main_categories import ListMainCategoriesView
from apps.business.views.list_pending_businesses import ListPendingBusinessesView
from apps.business.views.list_sub_categories import ListSubCategoriesView
from apps.business.views.load_business_categories import LoadBusinessCategoriesView
from apps.business.views.report_business import ReportBusinessView
from apps.business.views.resolve_business_report import ResolveBusinessReportView
from apps.business.views.update_business import UpdateBusinessView

app_name = "business"

urlpatterns = [
    path("category/", ListMainCategoriesView.as_view(), name="list-main-categories"),
    path("subcategory/<int:id>/", ListSubCategoriesView.as_view(), name="list-sub-categories"),
    path("create-category/", LoadBusinessCategoriesView.as_view(), name="load-categories"),
    path("", ListBusinessAdvertisementsView.as_view(), name="advertisements"),
    path("create/", CreateBusinessView.as_view(), name="create"),
    path("<int:id>/", UpdateBusinessView.as_view(), name="update"),
    path("<int:id>/delete/", DeleteBusinessView.as_view(), name="delete"),
    path("approve-decline/", ApproveDeclineBusinessView.as_view(), name="approve-decline"),
    path("pending-list/", ListPendingBusinessesView.as_view(), name="pending-list"),
    path("report/", ReportBusinessView.as_view(), name="report-business"),
    path("reports/", ListBusinessReportsView.as_view(), name="list-reports"),
    path("reports/resolve/", ResolveBusinessReportView.as_view(), name="resolve-report"),
]

