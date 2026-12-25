from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.geography.models import District, SubDistrict
from apps.geography.utils import resolve_geography
from main.cache import cached_json_response
from main.responses import api_response
from main.translations import get_translations


class ListSubDistrictsView(APIView):
    @extend_schema(
        parameters=[
            OpenApiParameter("district_id", str, OpenApiParameter.QUERY, required=True),
            OpenApiParameter("search", str, OpenApiParameter.QUERY, required=False),
        ]
    )
    def get(self, request):
        translations = get_translations(request)
        district_id = request.query_params.get("district_id")
        search = request.query_params.get("search", "")

        if not district_id:
            return api_response(
                ok=False,
                message=translations.get("parameter_id_required", "Parameter ID is required"),
                http_code=400,
            )

        district = resolve_geography(District, district_id)
        if not district:
            return api_response(
                ok=False,
                message=translations.get(
                    "invalid_district_id",
                    "Invalid district_id. Fetch a valid ObjectId from /api/geography/district/.",
                ),
                http_code=400,
            )

        if not search:
            lang = getattr(request, "language", "en")

            def build():
                data = [
                    {"id": str(s.pk), "sub_district_name": s.name}
                    for s in SubDistrict.objects.filter(district=district)
                ]
                if not data:
                    return {"status": False, "message": translations.get("no_data_found", "No data found"), "data": []}
                return {
                    "status": True,
                    "message": translations.get("data_found_successfully", "Data Found Successfully"),
                    "data": data,
                }

            return cached_json_response(
                request, cache_key=f"geo:sub_districts:{district.pk}:{lang}", max_age=86400, builder=build
            )

        sub_districts = SubDistrict.objects.filter(district=district, name__istartswith=search)

        if not sub_districts.exists():
            return api_response(ok=False, message=translations.get("no_data_found", "No data found"), data=[])

        data = [{"id": str(s.pk), "sub_district_name": s.name} for s in sub_districts]
        return api_response(
            ok=True, message=translations.get("data_found_successfully", "Data Found Successfully"), data=data
        )
