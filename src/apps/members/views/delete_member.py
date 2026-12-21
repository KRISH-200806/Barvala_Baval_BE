from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.services.delete_member import delete_member
from main.responses import api_response
from main.translations import get_translations


class DeleteMemberView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    def delete(self, request):
        translations = get_translations(request)
        delete_member(member=request.user)
        return api_response(
            ok=True, message=translations.get("user_deleted_successfully", "User deleted successfully")
        )
