from rest_framework.views import APIView

from apps.gallery.exceptions import SnehmilanYearNotFoundError
from apps.gallery.services.delete_snehmilan_year import delete_snehmilan_year
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.translations import get_translations


class DeleteSnehmilanYearView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    def delete(self, request, id):
        translations = get_translations(request)

        try:
            delete_snehmilan_year(year_id=id)
        except SnehmilanYearNotFoundError:
            return api_response(
                ok=False, message=translations.get("year_not_found", "Year not found."), http_code=400
            )

        return api_response(ok=True, message=translations.get("year_deleted", "Year deleted successfully"))
