from rest_framework.views import APIView

from apps.members.models import MemberEnglish
from apps.members.tokens import decode_member_token_status, generate_member_jwt
from main.responses import api_response


class RefreshMemberTokenView(APIView):
    def post(self, request):
        raw_token = (
            request.data.get("refresh_token")
            or request.data.get("token")
            or request.headers.get("Authorization", "")
        )
        member_id, error_code = decode_member_token_status(str(raw_token))
        if member_id is None:
            code = error_code or "token_invalid"
            msg = "Session expired" if code == "token_expired" else "Invalid JWT token"
            return api_response(ok=False, message=msg, http_code=401, code=code)

        member = MemberEnglish.objects.filter(id=member_id, is_deleted=False, is_approved=True).first()
        if not member:
            return api_response(ok=False, message="Member not found or inactive", http_code=401, code="member_deleted")

        new_token = generate_member_jwt(member)
        return api_response(ok=True, message="Token refreshed successfully", token=new_token)
