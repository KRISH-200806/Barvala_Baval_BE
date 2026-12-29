from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.services.set_onesignal_player import set_onesignal_player
from main.responses import api_response
from main.translations import get_translations


class LogoutMemberView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    def post(self, request):
        translations = get_translations(request)
        set_onesignal_player(member=request.user, onesignal_id="")
        return api_response(ok=True, message=translations.get("logout_successful", "Logout successful"))
