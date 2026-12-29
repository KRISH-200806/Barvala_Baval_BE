from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.events.services.create_notification import create_notification
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class CreateNotificationRequestSerializer(BaseSerializer):
    mobile_number = serializers.CharField(max_length=100)
    message = serializers.CharField(max_length=300)
    date = serializers.DateField()
    status = serializers.BooleanField(required=False, default=True)


class CreateNotificationView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=CreateNotificationRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = CreateNotificationRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        notification = create_notification(
            mobile_number=data["mobile_number"], message=data["message"], date=data["date"], status=data.get("status", True)
        )

        return api_response(
            ok=True,
            message=translations.get("notification_created_successfully", "Notification created successfully"),
            data={"id": notification.id},
        )
