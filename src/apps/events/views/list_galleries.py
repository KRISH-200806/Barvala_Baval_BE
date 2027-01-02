from rest_framework.views import APIView

from apps.events.models import Gallery
from main.responses import api_response
from main.translations import get_translations
from main.utils import get_full_media_url


class ListGalleriesView(APIView):
    def get(self, request):
        translations = get_translations(request)

        data = [
            {
                "id": g.id,
                "title": g.title,
                "type": g.type,
                "status": g.status,
                "images": [get_full_media_url(img.image, request) for img in g.images.all()],
            }
            for g in Gallery.objects.prefetch_related("images").all()
        ]

        return api_response(
            ok=True, message=translations.get("gallery_fetched_successfully", "Gallery fetched successfully"), data=data
        )
