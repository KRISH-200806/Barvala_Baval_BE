from rest_framework.views import APIView

from apps.business.services.load_business_categories import load_business_categories
from main.responses import api_response
from main.translations import get_translations


class LoadBusinessCategoriesView(APIView):
    def post(self, request):
        translations = get_translations(request)
        created_count = load_business_categories()
        return api_response(
            ok=True,
            message=translations.get("data_stored_successfully", "Data stored successfully"),
            created_count=created_count,
        )
