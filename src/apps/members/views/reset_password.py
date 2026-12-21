from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.services.reset_member_password import reset_member_password
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class ResetPasswordRequestSerializer(BaseSerializer):
    password = serializers.CharField(write_only=True, min_length=6)


class ResetPasswordView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=ResetPasswordRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = ResetPasswordRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        reset_member_password(member=request.user, new_password=data["password"])

        return api_response(
            ok=True, message=translations.get("password_reset_success", "Password has been reset successfully")
        )
