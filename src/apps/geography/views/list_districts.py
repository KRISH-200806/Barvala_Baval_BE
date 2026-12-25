from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.geography.models import District
from main.cache import cached_json_response
from main.responses import api_response
from main.translations import get_translations


class ListDistrictsView(APIView):
    @extend_schema(parameters=[OpenApiParameter("search", str, OpenApiParameter.QUERY, required=False)])
    def get(self, request):
        translations = get_translations(request)
        search = request.query_params.get("search", "")
        lang = getattr(request, "language", "en")

        if not search:
            def build():
                data = [{"id": str(d.pk), "district_name": d.name} for d in District.objects.all()]
                if not data:
                    return {"status": False, "message": translations.get("no_data_found", "No data found"), "data": []}
                return {"status": True, "message": translations.get("data_found_successfully", "Data Found Successfully"), "data": data}

            return cached_json_response(request, cache_key=f"geo:districts:{lang}", max_age=86400, builder=build)

        districts = District.objects.filter(name__istartswith=search)
        if not districts.exists():
            return api_response(ok=False, message=translations.get("no_data_found", "No data found"), data=[])

        data = [{"id": str(d.pk), "district_name": d.name} for d in districts]
        return api_response(
            ok=True, message=translations.get("data_found_successfully", "Data Found Successfully"), data=data
        )
