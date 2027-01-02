from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.geography.models import Area, District
from apps.geography.utils import get_allowed_village_name
from main.cache import cached_json_response
from main.responses import api_response
from main.translations import get_translations


class ListDistrictsView(APIView):
    @extend_schema(parameters=[OpenApiParameter("search", str, OpenApiParameter.QUERY, required=False)])
    def get(self, request):
        translations = get_translations(request)
        search = request.query_params.get("search", "")
        lang = getattr(request, "language", "en")
        allowed_village = get_allowed_village_name()

        base_qs = District.objects.order_by("id")
        if allowed_village:
            allowed_dist_ids = list(
                Area.objects.filter(name__iexact=allowed_village)
                .values_list("sub_district__district_id", flat=True)
                .distinct()
            )
            base_qs = base_qs.filter(id__in=allowed_dist_ids) if allowed_dist_ids else base_qs.none()

        if not search:
            def build():
                data = [{"id": str(d.pk), "district_name": d.name} for d in base_qs]
                if not data:
                    return {"status": False, "message": translations.get("no_data_found", "No data found"), "data": []}
                return {"status": True, "message": translations.get("data_found_successfully", "Data Found Successfully"), "data": data}

            cache_scope = (allowed_village.lower().replace(" ", "_")) or "all"
            return cached_json_response(
                request, cache_key=f"geo:districts:{cache_scope}:{lang}", max_age=86400, builder=build
            )

        districts = base_qs.filter(name__istartswith=search)
        if not districts.exists():
            return api_response(ok=False, message=translations.get("no_data_found", "No data found"), data=[])

        data = [{"id": str(d.pk), "district_name": d.name} for d in districts]
        return api_response(
            ok=True, message=translations.get("data_found_successfully", "Data Found Successfully"), data=data
        )
