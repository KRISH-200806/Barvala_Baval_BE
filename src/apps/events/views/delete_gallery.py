from rest_framework.views import APIView

from apps.events.exceptions import GalleryNotFoundError
from apps.events.services.delete_gallery import delete_gallery
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.translations import get_translations


class DeleteGalleryView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    def delete(self, request, id):
        translations = get_translations(request)

        try:
            delete_gallery(gallery_id=id)
        except GalleryNotFoundError:
            return api_response(
                ok=False, message=translations.get("gallery_not_found", "Gallery not found"), http_code=400
            )

        return api_response(
            ok=True, message=translations.get("gallery_deleted_successfully", "Gallery deleted successfully")
        )
