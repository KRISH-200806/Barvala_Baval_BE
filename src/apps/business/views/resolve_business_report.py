from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.business.exceptions import (
    BusinessReportNotFoundError,
    RejectionReasonRequiredError,
)
from apps.business.services.resolve_business_report import resolve_business_report
from apps.members.authentication import MemberJWTAuthentication
from apps.members.permissions import IsAdminMember
from main.responses import api_response
from main.serializers import BaseSerializer, ObjectIdField
from main.translations import get_translations


class ResolveBusinessReportRequestSerializer(BaseSerializer):
    report_id = ObjectIdField()
    approve = serializers.BooleanField()
    rejection_reason = serializers.CharField(required=False, allow_blank=True, default="")


class ResolveBusinessReportView(APIView):
    authentication_classes = [MemberJWTAuthentication]
    permission_classes = [IsAdminMember]

    @extend_schema(request=ResolveBusinessReportRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = ResolveBusinessReportRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            resolve_business_report(
                report_id=data["report_id"],
                approve=data["approve"],
                rejection_reason=data.get("rejection_reason", ""),
            )
        except BusinessReportNotFoundError:
            return api_response(
                ok=False,
                message=translations.get("report_not_found", "Business report not found"),
                http_code=400,
            )
        except RejectionReasonRequiredError:
            return api_response(
                ok=False,
                message=translations.get(
                    "rejection_reason_required", "Rejection reason is required"
                ),
                http_code=400,
            )

        return api_response(
            ok=True,
            message=translations.get(
                "report_resolved_successfully",
                "Business report resolved successfully",
            ),
        )
