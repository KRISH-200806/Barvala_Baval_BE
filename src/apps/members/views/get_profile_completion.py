from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.models import MemberGujarati
from apps.members.services.profile_completion import calculate_profile_completion
from main.responses import api_response
from main.translations import get_request_language, get_translations
from main.utils import get_full_media_url


class GetProfileCompletionView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    def get(self, request):
        translations = get_translations(request)
        language = get_request_language(request)
        en_member = request.user

        if language == "gu":
            member = MemberGujarati.objects.filter(member=en_member).first() or en_member
        else:
            member = en_member

        data = {
            "completion_percentage": calculate_profile_completion(member),
            "profile_image": get_full_media_url(member.profile_image, request),
            "username": member.name,
        }

        return api_response(
            ok=True,
            message=translations.get("profile_completion_success", "Profile completion fetched successfully"),
            data=data,
        )
