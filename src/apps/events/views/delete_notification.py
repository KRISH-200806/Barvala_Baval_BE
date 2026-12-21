from rest_framework.views import APIView

from apps.events.exceptions import NotificationNotFoundError
from apps.events.services.delete_notification import delete_notification
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.translations import get_translations


class DeleteNotificationView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    def delete(self, request, id):
        translations = get_translations(request)

        try:
            delete_notification(notification_id=id)
        except NotificationNotFoundError:
            return api_response(
                ok=False, message=translations.get("notification_not_found", "Notification not found"), http_code=400
            )

        return api_response(
            ok=True, message=translations.get("notification_deleted_successfully", "Notification deleted successfully")
        )
