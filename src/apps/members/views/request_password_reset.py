from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.members.exceptions import MemberNotFoundError
from apps.members.services.request_password_reset import request_password_reset
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class RequestPasswordResetRequestSerializer(BaseSerializer):
    email = serializers.EmailField()


class RequestPasswordResetView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "otp"

    @extend_schema(request=RequestPasswordResetRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = RequestPasswordResetRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            request_password_reset(email=data["email"])
        except MemberNotFoundError:
            return api_response(
                ok=False, message=translations.get("please_signup", "Please Sign Up first."), http_code=400
            )

        return api_response(ok=True, message=translations.get("otp_sent", "OTP sent successfully"))
