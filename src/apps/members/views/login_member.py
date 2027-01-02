from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.members.exceptions import InvalidCredentialsError, MemberDeletedError, MemberNotApprovedError, MemberNotFoundError
from apps.members.services.authenticate_member import authenticate_member
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_request_language, get_translations


class LoginMemberRequestSerializer(BaseSerializer):
    creds = serializers.CharField()
    password = serializers.CharField(write_only=True)


class LoginMemberView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    @extend_schema(request=LoginMemberRequestSerializer)
    def post(self, request):
        translations = get_translations(request)
        language = get_request_language(request)

        request_serializer = LoginMemberRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            result = authenticate_member(creds=data["creds"], password=data["password"], language=language)
        except MemberNotFoundError:
            return api_response(
                ok=False,
                message=translations.get("please_signup_before_signin", "Please Sign Up Before Sign In"),
                http_code=400,
            )
        except MemberDeletedError:
            return api_response(
                ok=False, message=translations.get("account_deleted", "Your account has been deleted"), http_code=400
            )
        except InvalidCredentialsError:
            return api_response(
                ok=False, message=translations.get("invalid_credentials", "Invalid credentials"), http_code=400
            )
        except MemberNotApprovedError:
            return api_response(
                ok=False,
                message=translations.get("user_not_approved", "User not approved by admin"),
                http_code=400,
                code="member_not_approved",
            )

        return api_response(
            ok=True,
            message=translations.get("login_successful", "Login successful"),
            token=result["token"],
            is_admin=result["is_admin"],
            user_id=result["member_id"],
        )
