from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.business.models import BusinessReport
from apps.members.authentication import MemberJWTAuthentication
from apps.members.permissions import IsAdminMember
from main.pagination import DefaultPagination
from main.responses import api_response
from main.translations import get_translations


class ListBusinessReportsView(APIView):
    authentication_classes = [MemberJWTAuthentication]
    permission_classes = [IsAdminMember]
    pagination_class = DefaultPagination

    @extend_schema(
        parameters=[
            OpenApiParameter(
                "status",
                str,
                OpenApiParameter.QUERY,
                required=False,
                description="Filter reports by status (pending, approved, rejected, all)",
            )
        ]
    )
    def get(self, request):
        translations = get_translations(request)
        status_filter = request.GET.get("status", "pending")

        reports = BusinessReport.objects.select_related(
            "business",
            "business__member",
            "reporter",
        ).order_by("-created_at", "-id")

        if status_filter != "all":
            reports = reports.filter(status=status_filter)

        paginator = self.pagination_class()
        paginated_qs = paginator.paginate_queryset(reports, request)

        paginated_data = [
            {
                "report_id": r.id,
                "reason": r.reason,
                "status": r.status,
                "rejection_reason": r.rejection_reason,
                "created_at": r.created_at.isoformat(),
                "business": {
                    "id": r.business.id,
                    "name": r.business.business_name,
                    "owner": (
                        " ".join(p for p in (r.business.member.name, r.business.member.surname) if p)
                        if r.business.member
                        else ""
                    ),
                    "phone": r.business.phone_number,
                },
                "reporter": {
                    "id": r.reporter.id,
                    "name": " ".join(p for p in (r.reporter.name, r.reporter.surname) if p),
                    "email": r.reporter.email,
                },
            }
            for r in (paginated_qs if paginated_qs is not None else [])
        ]

        return paginator.get_paginated_response(
            {
                "status": True,
                "message": translations.get(
                    "reports_fetched_successfully",
                    "Business reports fetched successfully",
                ),
                "reports": paginated_data,
            }
        )
