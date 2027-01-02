from bson import ObjectId
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.views import APIView

from apps.results.models import UserResult
from main.responses import api_response
from main.translations import get_translations
from main.utils import get_full_media_url


def _serialize(request, result):
    return {
        "id": result.id,
        "user_id": result.user_id,
        "user_name": result.user.name,
        "snehmilan_year_id": result.snehmilan_year_id,
        "snehmilan_year": result.snehmilan_year.year,
        "name": result.name,
        "standard": result.std.standard if result.std else "",
        "file": get_full_media_url(result.file, request),
        "created_at": result.created_at,
    }


class ListUserResultsView(APIView):
    @extend_schema(parameters=[OpenApiParameter("user_id", str, OpenApiParameter.QUERY, required=False)])
    def get(self, request):
        translations = get_translations(request)
        member_id = request.query_params.get("user_id")

        base_qs = UserResult.objects.select_related("user", "snehmilan_year", "std").only(
            "id",
            "user_id",
            "user__name",
            "snehmilan_year_id",
            "snehmilan_year__year",
            "std_id",
            "std__standard",
            "name",
            "file",
            "created_at",
        )

        if member_id:
            if not ObjectId.is_valid(str(member_id)):
                return api_response(ok=False, message="Invalid user_id. Must be a valid ObjectId.", http_code=400)
            result = base_qs.filter(user=member_id).first()
            if not result:
                return api_response(
                    ok=False, message=translations.get("student_not_found", "Result not found"), http_code=404
                )
            return api_response(ok=True, message="Result fetched", data=_serialize(request, result))

        results = base_qs.order_by("-id")
        data = [_serialize(request, r) for r in results]
        return api_response(ok=True, message="Results fetched", data=data)
