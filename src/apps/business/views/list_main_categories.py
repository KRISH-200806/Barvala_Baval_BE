from rest_framework.views import APIView

from apps.business.models import MainCategory
from main.cache import etag_json_response
from main.translations import get_translations


class ListMainCategoriesView(APIView):
    def get(self, request):
        translations = get_translations(request)
        data = [{"id": str(c.id), "name": c.name} for c in MainCategory.objects.only("id", "name").order_by("name")]
        payload = {
            "status": True,
            "message": translations.get("main_categories_fetched", "Main categories fetched successfully"),
            "data": data,
        }
        return etag_json_response(request, payload)
