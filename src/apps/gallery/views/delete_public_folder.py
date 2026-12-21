from rest_framework.views import APIView

from apps.gallery.exceptions import PublicFolderNotFoundError
from apps.gallery.services.delete_public_folder import delete_public_folder
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.translations import get_translations


class DeletePublicFolderView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    def delete(self, request, id):
        translations = get_translations(request)

        try:
            delete_public_folder(folder_id=id)
        except PublicFolderNotFoundError:
            return api_response(
                ok=False, message=translations.get("folder_not_found", "Folder not found"), http_code=400
            )

        return api_response(
            ok=True, message=translations.get("folder_deleted", "Folder and associated images deleted successfully")
        )
