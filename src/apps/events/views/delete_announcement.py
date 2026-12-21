from rest_framework.views import APIView

from apps.events.exceptions import AnnouncementNotFoundError
from apps.events.services.delete_announcement import delete_announcement
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.translations import get_translations


class DeleteAnnouncementView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    def delete(self, request, id):
        translations = get_translations(request)

        try:
            delete_announcement(announcement_id=id)
        except AnnouncementNotFoundError:
            return api_response(
                ok=False, message=translations.get("announcement_not_found", "Announcement not found"), http_code=400
            )

        return api_response(
            ok=True, message=translations.get("announcement_deleted_successfully", "Announcement deleted successfully")
        )
