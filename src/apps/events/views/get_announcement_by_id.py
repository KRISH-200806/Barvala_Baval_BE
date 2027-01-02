from bson import ObjectId
from rest_framework.views import APIView

from apps.events.models import Announcements
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.translations import get_translations
from main.utils import get_full_media_url


class GetAnnouncementByIdView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    def get(self, request, id):
        translations = get_translations(request)

        if not ObjectId.is_valid(str(id)):
            return api_response(
                ok=False, message=translations.get("announcement_not_found", "Announcement not found"), http_code=400
            )

        try:
            announcement = Announcements.objects.get(id=id, is_deleted=False)
        except Announcements.DoesNotExist:
            return api_response(
                ok=False, message=translations.get("announcement_not_found", "Announcement not found"), http_code=400
            )

        return api_response(
            ok=True,
            message=translations.get("announcements_fetched_successfully", "Announcements fetched successfully"),
            announcement={
                "id": announcement.id,
                "image": get_full_media_url(announcement.image, request),
                "title": announcement.title,
                "show_result_button": announcement.show_result_button,
                "date": announcement.date,
            },
        )
