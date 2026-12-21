from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.geography.models import Area
from main.cache import cached_json_response
from main.responses import api_response
from main.translations import get_translations


class ListAreasView(APIView):
    @extend_schema(
        parameters=[
            OpenApiParameter("sub_district_id", int, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("search", str, OpenApiParameter.QUERY, required=False),
        ]
    )
    def get(self, request):
        translations = get_translations(request)
        sub_district_id = request.query_params.get("sub_district_id")
        search = request.query_params.get("search", "")

        if not search:
            lang = getattr(request, "language", "en")

            def build():
                qs = Area.objects.filter(sub_district_id=sub_district_id) if sub_district_id else Area.objects.all()
                data = [{"id": a.pk, "village_name": a.name} for a in qs]
                if not data:
                    return {"status": False, "message": translations.get("no_data_found", "No data found"), "data": []}
                return {"status": True, "message": translations.get("data_found_successfully", "Data Found Successfully"), "data": data}

            return cached_json_response(
                request, cache_key=f"geo:areas:{sub_district_id or 'all'}:{lang}", max_age=86400, builder=build
            )

        areas = Area.objects.filter(sub_district_id=sub_district_id) if sub_district_id else Area.objects.all()
        if search:
            areas = areas.filter(name__istartswith=search)

        if not areas.exists():
            return api_response(ok=False, message=translations.get("no_data_found", "No data found"), data=[])

        data = [{"id": a.pk, "village_name": a.name} for a in areas]
        return api_response(
            ok=True, message=translations.get("data_found_successfully", "Data Found Successfully"), data=data
        )
