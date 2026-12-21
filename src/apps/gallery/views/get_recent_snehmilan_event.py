from rest_framework.views import APIView

from apps.gallery.models import SnehmilanYear
from main.responses import api_response
from main.translations import get_translations
from main.utils import get_full_media_url


class GetRecentSnehmilanEventView(APIView):
    def get(self, request):
        translations = get_translations(request)

        recent_year = SnehmilanYear.objects.order_by("-created_at").first()
        if not recent_year:
            return api_response(
                ok=False, message=translations.get("no_years_found", "No years found."), http_code=400
            )

        data = {"year": recent_year.year, "image": [{"url": get_full_media_url(asset.url, request)} for asset in recent_year.assets.all()[:6]]}

        return api_response(
            ok=True,
            message=translations.get("recent_year_assets_fetched_successfully", "Recent year and assets fetched successfully."),
            data=data,
        )
