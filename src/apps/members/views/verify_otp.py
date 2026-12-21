from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.members.exceptions import InvalidOTPError
from apps.members.services.verify_otp import verify_otp
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class VerifyOTPRequestSerializer(BaseSerializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=4)


class VerifyOTPView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "otp"

    @extend_schema(request=VerifyOTPRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = VerifyOTPRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            result = verify_otp(email=data["email"], otp=data["otp"])
        except InvalidOTPError:
            return api_response(ok=False, message=translations.get("invalid_otp", "Invalid OTP"), http_code=400)

        return api_response(
            ok=True,
            message=translations.get("otp_verified_successfully", "OTP verified successfully"),
            token=result["token"],
            user_id=result["member_id"],
        )
