from rest_framework.views import APIView

from apps.business.models import MainCategory
from main.cache import cached_json_response
from main.translations import get_translations


class ListMainCategoriesView(APIView):
    def get(self, request):
        translations = get_translations(request)
        lang = getattr(request, "language", "en")

        def build():
            data = [{"id": str(c.id), "name": c.name} for c in MainCategory.objects.all()]
            return {
                "status": True,
                "message": translations.get("main_categories_fetched", "Main categories fetched successfully"),
                "data": data,
            }

        return cached_json_response(request, cache_key=f"business:categories:{lang}", max_age=3600, builder=build)
