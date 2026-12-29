from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.business.exceptions import BusinessNotFoundError, CannotReportOwnBusinessError
from apps.business.services.report_business import report_business
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.serializers import BaseSerializer, ObjectIdField
from main.translations import get_translations


class ReportBusinessRequestSerializer(BaseSerializer):
    business_id = ObjectIdField()
    reason = serializers.CharField()


class ReportBusinessView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=ReportBusinessRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = ReportBusinessRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            report_business(
                reporter=request.user,
                business_id=data["business_id"],
                reason=data["reason"],
            )
        except BusinessNotFoundError:
            return api_response(
                ok=False,
                message=translations.get("business_not_found", "Business not found"),
                http_code=400,
            )
        except CannotReportOwnBusinessError:
            return api_response(
                ok=False,
                message=translations.get(
                    "cannot_report_own_business", "You cannot report your own business"
                ),
                http_code=400,
            )


        return api_response(
            ok=True,
            message=translations.get(
                "business_reported_successfully",
                "Your report has been sent for verification.",
            ),
        )
