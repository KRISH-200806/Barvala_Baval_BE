from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.services.set_onesignal_player import set_onesignal_player
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class SetOnesignalPlayerRequestSerializer(BaseSerializer):
    onesignal_id = serializers.CharField(max_length=255)


class SetOnesignalPlayerView(APIView):
    authentication_classes = [MemberJWTAuthentication]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "onesignal"

    @extend_schema(request=SetOnesignalPlayerRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = SetOnesignalPlayerRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        set_onesignal_player(member=request.user, onesignal_id=data["onesignal_id"])
        return api_response(
            ok=True, message=translations.get("onesignal_stored_successfully", "OneSignal ID Stored Successfully")
        )
