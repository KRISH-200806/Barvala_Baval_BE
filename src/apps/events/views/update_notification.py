from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.events.exceptions import NotificationNotFoundError
from apps.events.services.update_notification import update_notification
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class UpdateNotificationRequestSerializer(BaseSerializer):
    mobile_number = serializers.CharField(max_length=100, required=False)
    message = serializers.CharField(max_length=300, required=False)
    date = serializers.DateField(required=False)
    status = serializers.BooleanField(required=False)


class UpdateNotificationView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=UpdateNotificationRequestSerializer)
    def put(self, request, id):
        translations = get_translations(request)

        request_serializer = UpdateNotificationRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            notification = update_notification(
                notification_id=id,
                mobile_number=data.get("mobile_number"),
                message=data.get("message"),
                date=data.get("date"),
                status=data.get("status"),
            )
        except NotificationNotFoundError:
            return api_response(
                ok=False, message=translations.get("notification_not_found", "Notification not found"), http_code=400
            )

        return api_response(
            ok=True,
            message=translations.get("notification_updated_successfully", "Notification updated successfully"),
            data={"id": notification.id},
        )
