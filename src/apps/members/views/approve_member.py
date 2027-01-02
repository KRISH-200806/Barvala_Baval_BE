from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.exceptions import MemberNotFoundError
from apps.members.permissions import IsAdminMember
from apps.members.services.approve_member import approve_member
from main.responses import api_response
from main.serializers import BaseSerializer, ObjectIdField
from main.translations import get_request_language, get_translations


class ApproveMemberRequestSerializer(BaseSerializer):
    user_id = ObjectIdField()
    is_approved = serializers.BooleanField(default=True)


class ApproveMemberView(APIView):
    authentication_classes = [MemberJWTAuthentication]
    permission_classes = [IsAdminMember]

    @extend_schema(request=ApproveMemberRequestSerializer)
    def put(self, request):
        translations = get_translations(request)
        language = get_request_language(request)

        request_serializer = ApproveMemberRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            approve_member(member_id=data["user_id"], is_approved=data["is_approved"], language=language)
        except MemberNotFoundError:
            return api_response(
                ok=False, message=translations.get("user_does_not_exist", "User does not exist"), http_code=400
            )

        msg_key = "user_approved_successfully" if data["is_approved"] else "user_declined_successfully"
        default_msg = "User approved successfully" if data["is_approved"] else "User declined successfully"

        return api_response(
            ok=True, message=translations.get(msg_key, default_msg)
        )
