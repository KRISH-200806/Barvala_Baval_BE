from bson import ObjectId
from rest_framework.views import APIView

from apps.business.models import MainCategory
from main.cache import cached_json_response
from main.responses import api_response
from main.translations import get_translations


class ListSubCategoriesView(APIView):
    def get(self, request, id):
        translations = get_translations(request)
        lang = getattr(request, "language", "en")

        main_category = MainCategory.objects.filter(id=id).first() if ObjectId.is_valid(str(id)) else None
        if not main_category:
            return api_response(
                ok=False, message=translations.get("main_category_not_found", "Main category not found"), http_code=400
            )

        def build():
            data = [{"id": str(s.id), "name": s.name} for s in main_category.subcategories.all()]
            return {
                "status": True,
                "message": translations.get("subcategories_fetched", "Subcategories fetched successfully"),
                "data": data,
            }

        return cached_json_response(
            request, cache_key=f"business:subcategories:{id}:{lang}", max_age=3600, builder=build
        )
