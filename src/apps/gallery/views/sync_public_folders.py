from rest_framework.views import APIView

from apps.gallery.exceptions import GoogleDriveNotConfiguredError
from apps.gallery.services.sync_public_folders import sync_public_folders
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.translations import get_translations


class SyncPublicFoldersView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    def post(self, request):
        translations = get_translations(request)

        try:
            created_count = sync_public_folders()
        except GoogleDriveNotConfiguredError:
            return api_response(
                ok=False, message="Google Drive is not configured yet", http_code=400
            )

        return api_response(
            ok=True,
            message=translations.get("data_uploaded_successfully", "Data successfully uploaded to the database."),
            created_count=created_count,
        )
