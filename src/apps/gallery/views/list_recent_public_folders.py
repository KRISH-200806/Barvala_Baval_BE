from rest_framework.views import APIView

from apps.gallery.models import PublicFolder, PublicImage
from main.responses import api_response
from main.translations import get_translations


class ListRecentPublicFoldersView(APIView):
    def get(self, request):
        translations = get_translations(request)

        folders = PublicFolder.objects.all().order_by("-created_at")

        data = [
            {
                "id": folder.id,
                "folder_name": folder.folder_name,
                "created_at": folder.created_at,
                "images": [
                    {"image_id": img.image_id, "name": img.name, "type": img.type, "image_url": img.image_url}
                    for img in PublicImage.objects.filter(folder=folder)[:6]
                ],
            }
            for folder in folders
        ]

        return api_response(
            ok=True, message=translations.get("folders_fetched", "Folders fetched successfully"), data={"folder_data": data}
        )
