from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.business.exceptions import BusinessNotFoundError
from apps.business.services.approve_decline_business import approve_decline_business
from apps.members.authentication import MemberJWTAuthentication
from apps.members.permissions import IsAdminMember
from main.responses import api_response
from main.serializers import BaseSerializer, ObjectIdField
from main.translations import get_translations


class ApproveDeclineBusinessRequestSerializer(BaseSerializer):
    business_id = ObjectIdField()
    approve = serializers.BooleanField()
    note = serializers.CharField(required=False, allow_blank=True, default="")


class ApproveDeclineBusinessView(APIView):
    authentication_classes = [MemberJWTAuthentication]
    permission_classes = [IsAdminMember]

    @extend_schema(request=ApproveDeclineBusinessRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = ApproveDeclineBusinessRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            business = approve_decline_business(
                business_id=data["business_id"], approve=data["approve"], note=data.get("note", "")
            )
        except BusinessNotFoundError:
            return api_response(
                ok=False, message=translations.get("business_not_found", "Business not found"), http_code=400
            )

        message = "Business approved" if data["approve"] else "Business declined"
        return api_response(ok=True, message=message, business_id=business.id)
