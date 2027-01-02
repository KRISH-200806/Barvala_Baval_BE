from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.gallery.models import PublicFolder
from main.responses import api_response
from main.translations import get_translations


def _folder_images(folder):
    return [
        {"name": img.name, "id": img.image_id, "type": img.type, "image_url": img.image_url}
        for img in folder.publicimage_set.all()
    ]


class ListPublicFoldersView(APIView):
    @extend_schema(parameters=[OpenApiParameter("folder_name", str, OpenApiParameter.QUERY, required=False)])
    def get(self, request):
        translations = get_translations(request)
        folder_name = request.query_params.get("folder_name")

        if folder_name:
            folder = PublicFolder.objects.prefetch_related("publicimage_set").filter(folder_name=folder_name).first()
            if not folder:
                return api_response(
                    ok=False, message=translations.get("folder_not_found", "Folder not found"), http_code=400
                )
            data = {"folder_name": folder.folder_name, "folder_id": folder.folder_id, "images": _folder_images(folder)}
            return api_response(
                ok=True, message=translations.get("folder_fetched", "Image fetched successfully"), data=data
            )

        data = [
            {"folder_name": f.folder_name, "folder_id": f.folder_id, "images": _folder_images(f)}
            for f in PublicFolder.objects.prefetch_related("publicimage_set").all()
        ]
        return api_response(ok=True, message=translations.get("folders_fetched", "Folders fetched successfully"), data=data)
