from bson import ObjectId
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from apps.members.models import MemberEnglish
from apps.members.tokens import decode_member_token_status


class MemberJWTAuthentication(BaseAuthentication):
    """Tokens are always issued for the canonical MemberEnglish record (see
    services/authenticate_member.py) — request.user is always a MemberEnglish
    instance, regardless of which language the member logged in with."""

    def authenticate_header(self, request):
        return "Bearer"

    def authenticate(self, request):
        authorization_header = request.headers.get("Authorization")
        if not authorization_header:
            raise AuthenticationFailed({"status": False, "code": "token_invalid", "message": "JWT Token Required"})

        member_id, error_code = decode_member_token_status(authorization_header)
        if member_id is None:
            if error_code == "token_expired":
                raise AuthenticationFailed({"status": False, "code": "token_expired", "message": "Session expired"})
            raise AuthenticationFailed({"status": False, "code": "token_invalid", "message": "Invalid JWT token"})

        if not ObjectId.is_valid(str(member_id)):
            raise AuthenticationFailed({"status": False, "code": "token_invalid", "message": "Invalid JWT token"})

        try:
            member = MemberEnglish.objects.select_related("area", "sub_district", "district").get(id=member_id)
        except (MemberEnglish.DoesNotExist, DjangoValidationError):
            raise AuthenticationFailed({"status": False, "code": "member_deleted", "message": "Member does not exist"})

        if member.is_deleted:
            raise AuthenticationFailed({"status": False, "code": "member_deleted", "message": "Account deleted"})

        if not member.is_approved:
            raise AuthenticationFailed(
                {"status": False, "code": "member_not_approved", "message": "Member not approved by admin"}
            )

        return member, None
