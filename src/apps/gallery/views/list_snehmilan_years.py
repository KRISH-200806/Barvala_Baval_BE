from rest_framework.views import APIView

from apps.gallery.models import SnehmilanYear
from main.responses import api_response
from main.translations import get_translations
from main.utils import get_full_media_url


class ListSnehmilanYearsView(APIView):
    def get(self, request):
        translations = get_translations(request)

        data = [
            {
                "id": year.id,
                "year": year.year,
                "images": [{"url": get_full_media_url(asset.url, request)} for asset in list(year.assets.all())[:6]],
            }
            for year in SnehmilanYear.objects.prefetch_related("assets").all()
        ]

        return api_response(
            ok=True, message=translations.get("data_fetched", "Data fetched successfully."), data={"year_data": data}
        )
