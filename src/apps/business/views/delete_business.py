from rest_framework.views import APIView

from apps.business.exceptions import BusinessNotFoundError, UnauthorizedBusinessAccessError
from apps.business.services.delete_business import delete_business
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.translations import get_translations


class DeleteBusinessView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    def delete(self, request, id):
        translations = get_translations(request)

        try:
            delete_business(member=request.user, business_id=id)
        except BusinessNotFoundError:
            return api_response(
                ok=False, message=translations.get("business_not_found", "Business not found"), http_code=400
            )
        except UnauthorizedBusinessAccessError:
            return api_response(
                ok=False, message=translations.get("unauthorized_access", "Unauthorized access"), http_code=403
            )

        return api_response(
            ok=True, message=translations.get("business_deleted_successfully", "Business deleted successfully")
        )
