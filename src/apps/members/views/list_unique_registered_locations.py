from rest_framework.views import APIView

from apps.members.models import MemberEnglish, MemberGujarati
from main.cache import cached_json_response
from main.translations import get_translations


class ListUniqueRegisteredLocationsView(APIView):
    def get(self, request):
        translations = get_translations(request)
        lang = getattr(request, "language", "en")

        def build():
            location_fields = (
                "area_id",
                "area__name",
                "sub_district_id",
                "sub_district__name",
                "district_id",
                "district__name",
            )
            en_locations = (
                MemberEnglish.objects.filter(is_deleted=False, is_approved=True).values(*location_fields).distinct()
            )
            gu_locations = (
                MemberGujarati.objects.filter(is_deleted=False, is_approved=True).values(*location_fields).distinct()
            )

            seen = set()
            data = []
            for location in list(en_locations) + list(gu_locations):
                key = (location["area_id"], location["sub_district_id"], location["district_id"])
                if key in seen or None in key:
                    continue
                seen.add(key)

                data.append(
                    {
                        "area_id": location["area_id"],
                        "area_name": location["area__name"] or "",
                        "sub_district_id": location["sub_district_id"],
                        "sub_district_name": location["sub_district__name"] or "",
                        "district_id": location["district_id"],
                        "district_name": location["district__name"] or "",
                    }
                )

            return {
                "status": True,
                "message": translations.get("data_found_successfully", "Data Found Successfully"),
                "total_unique_locations": len(data),
                "data": data,
            }

        return cached_json_response(
            request, cache_key=f"members:unique_locations:{lang}", max_age=300, builder=build
        )
