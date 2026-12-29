from rest_framework.views import APIView

from apps.gallery.models import PublicFolder, PublicImage
from main.responses import api_response
from main.translations import get_translations


class GetRecentPublicFolderEventView(APIView):
    def get(self, request):
        translations = get_translations(request)

        recent_folder = PublicFolder.objects.order_by("-created_at").first()
        if not recent_folder:
            return api_response(
                ok=False, message=translations.get("no_folders_found", "No folders found."), http_code=400
            )

        data = {
            "folder_name": recent_folder.folder_name,
            "images": [
                {"image_id": img.image_id, "name": img.name, "type": img.type, "image_url": img.image_url}
                for img in PublicImage.objects.filter(folder=recent_folder)[:6]
            ],
        }

        return api_response(
            ok=True,
            message=translations.get("recent_folder_images_fetched_successfully", "Recent folder and images fetched successfully."),
            data=data,
        )
