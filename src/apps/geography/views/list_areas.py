from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.geography.models import Area, SubDistrict
from apps.geography.utils import get_allowed_village_name, resolve_geography
from main.cache import cached_json_response
from main.responses import api_response
from main.translations import get_translations


class ListAreasView(APIView):
    @extend_schema(
        parameters=[
            OpenApiParameter("sub_district_id", str, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("search", str, OpenApiParameter.QUERY, required=False),
        ]
    )
    def get(self, request):
        translations = get_translations(request)
        sub_district_id = request.query_params.get("sub_district_id")
        search = request.query_params.get("search", "")

        sub_district = None
        if sub_district_id:
            sub_district = resolve_geography(SubDistrict, sub_district_id)
            if not sub_district:
                return api_response(
                    ok=False,
                    message=translations.get(
                        "invalid_sub_district_id",
                        "Invalid sub_district_id. Fetch a valid ObjectId from /api/geography/sub-district/.",
                    ),
                    http_code=400,
                )

        allowed_village = get_allowed_village_name()
        base_qs = (Area.objects.filter(sub_district=sub_district) if sub_district else Area.objects.all()).order_by("id")
        if allowed_village:
            base_qs = base_qs.filter(name__iexact=allowed_village)

        if not search:
            lang = getattr(request, "language", "en")

            def build():
                data = [{"id": str(a.pk), "village_name": a.name} for a in base_qs]
                if not data:
                    return {"status": False, "message": translations.get("no_data_found", "No data found"), "data": []}
                return {
                    "status": True,
                    "message": translations.get("data_found_successfully", "Data Found Successfully"),
                    "data": data,
                }

            cache_id = str(sub_district.pk) if sub_district else "all"
            cache_scope = (allowed_village.lower().replace(" ", "_")) or "all"
            return cached_json_response(
                request, cache_key=f"geo:areas:{cache_id}:{cache_scope}:{lang}", max_age=86400, builder=build
            )

        areas = base_qs.filter(name__istartswith=search)

        if not areas.exists():
            return api_response(ok=False, message=translations.get("no_data_found", "No data found"), data=[])

        data = [{"id": str(a.pk), "village_name": a.name} for a in areas]
        return api_response(
            ok=True, message=translations.get("data_found_successfully", "Data Found Successfully"), data=data
        )
