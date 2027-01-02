from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.geography.models import Area, District, SubDistrict
from apps.geography.utils import get_allowed_village_name, resolve_geography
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

        allowed_village = get_allowed_village_name()
        base_qs = SubDistrict.objects.filter(district=district).order_by("id")
        if allowed_village:
            allowed_sd_ids = list(
                Area.objects.filter(name__iexact=allowed_village, sub_district__district=district)
                .values_list("sub_district_id", flat=True)
                .distinct()
            )
            base_qs = base_qs.filter(id__in=allowed_sd_ids) if allowed_sd_ids else base_qs.none()

        if not search:
            lang = getattr(request, "language", "en")

            def build():
                data = [
                    {"id": str(s.pk), "sub_district_name": s.name}
                    for s in base_qs
                ]
                if not data:
                    return {"status": False, "message": translations.get("no_data_found", "No data found"), "data": []}
                return {
                    "status": True,
                    "message": translations.get("data_found_successfully", "Data Found Successfully"),
                    "data": data,
                }

            cache_scope = (allowed_village.lower().replace(" ", "_")) or "all"
            return cached_json_response(
                request, cache_key=f"geo:sub_districts:{district.pk}:{cache_scope}:{lang}", max_age=86400, builder=build
            )

        sub_districts = base_qs.filter(name__istartswith=search)

        if not sub_districts.exists():
            return api_response(ok=False, message=translations.get("no_data_found", "No data found"), data=[])

        data = [{"id": str(s.pk), "sub_district_name": s.name} for s in sub_districts]
        return api_response(
            ok=True, message=translations.get("data_found_successfully", "Data Found Successfully"), data=data
        )
