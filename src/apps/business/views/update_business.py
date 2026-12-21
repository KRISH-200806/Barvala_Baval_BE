from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.business.exceptions import BusinessNotFoundError, UnauthorizedBusinessAccessError
from apps.business.services.update_business import update_business
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class UpdateBusinessRequestSerializer(BaseSerializer):
    name = serializers.CharField(max_length=250, required=False)
    address = serializers.CharField(required=False)
    phone = serializers.CharField(max_length=15, required=False)
    whatsapp = serializers.CharField(max_length=15, required=False)
    category = serializers.IntegerField(required=False)
    sub_category = serializers.IntegerField(required=False)
    banner = serializers.FileField(required=False)


class UpdateBusinessView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=UpdateBusinessRequestSerializer)
    def put(self, request, id):
        translations = get_translations(request)

        request_serializer = UpdateBusinessRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            update_business(
                member=request.user,
                business_id=id,
                name=data.get("name"),
                address=data.get("address"),
                phone=data.get("phone"),
                whatsapp=data.get("whatsapp"),
                category_id=data.get("category"),
                sub_category_id=data.get("sub_category"),
                banner=data.get("banner"),
            )
        except BusinessNotFoundError:
            return api_response(
                ok=False, message=translations.get("business_not_found", "Business not found"), http_code=400
            )
        except UnauthorizedBusinessAccessError:
            return api_response(
                ok=False, message=translations.get("unauthorized_access", "Unauthorized access"), http_code=403
            )

        return api_response(
            ok=True, message=translations.get("business_updated_successfully", "Business updated successfully")
        )
