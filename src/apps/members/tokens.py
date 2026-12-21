from datetime import datetime, timedelta, timezone

from django.conf import settings
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken


def generate_member_jwt(member) -> str:
    refresh_token = RefreshToken.for_user(member)
    expiry = datetime.now(timezone.utc) + timedelta(days=settings.MEMBER_JWT_EXPIRY_DAYS)
    refresh_token.payload["exp"] = int(expiry.timestamp())
    return str(refresh_token)


def decode_member_token_status(authorization_header: str) -> tuple[int | None, str | None]:
    """Return (member_id, error_code) where error_code is None, 'token_expired', or 'token_invalid'."""
    if not authorization_header:
        return None, "token_invalid"
    token = authorization_header.replace("Bearer ", "").strip()
    if not token:
        return None, "token_invalid"
    try:
        return RefreshToken(token).payload["user_id"], None
    except TokenError as exc:
        msg = str(exc).lower()
        if "expired" in msg:
            return None, "token_expired"
        return None, "token_invalid"
    except KeyError:
        return None, "token_invalid"


def decode_member_token(authorization_header: str) -> int | None:
    member_id, _ = decode_member_token_status(authorization_header)
    return member_id
