from rest_framework.views import APIView

from apps.geography.services.load_geography_data import load_geography_data
from main.responses import api_response
from main.translations import get_translations


class LoadGeographyDataView(APIView):
    def post(self, request):
        translations = get_translations(request)
        try:
            created_count = load_geography_data()
        except Exception as e:
            return api_response(ok=False, message=f"{translations.get('error', 'Error')} --> {e}", http_code=400)

        return api_response(
            ok=True,
            message=translations.get("data_stored_successfully", "Data stored successfully"),
            created_count=created_count,
        )
