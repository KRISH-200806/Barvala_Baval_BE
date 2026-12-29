from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.exceptions import (
    CannotBlockAdminError,
    CannotBlockAsAdminError,
    CannotBlockSelfError,
    MemberNotFoundError,
)
from apps.members.services.block_member import block_member, unblock_member
from main.responses import api_response
from main.serializers import BaseSerializer, ObjectIdField
from main.translations import get_translations


class BlockMemberRequestSerializer(BaseSerializer):
    blocked_id = ObjectIdField()
    action = serializers.ChoiceField(choices=["block", "unblock"])


class BlockMemberView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=BlockMemberRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = BlockMemberRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        blocked_id = data["blocked_id"]
        action = data["action"]

        try:
            if action == "block":
                block_member(blocker=request.user, blocked_id=blocked_id)
                msg = translations.get("user_blocked_successfully", "User blocked successfully")
            else:
                unblock_member(blocker=request.user, blocked_id=blocked_id)
                msg = translations.get("user_unblocked_successfully", "User unblocked successfully")
        except CannotBlockSelfError:
            return api_response(
                ok=False,
                message=translations.get("cannot_block_self", "You cannot block yourself"),
                http_code=400,
            )
        except CannotBlockAsAdminError:
            return api_response(
                ok=False,
                message=translations.get("cannot_block_as_admin", "You cannot block as admin"),
                http_code=400,
            )
        except CannotBlockAdminError:
            return api_response(
                ok=False,
                message=translations.get("cannot_block_admin", "You cannot block an admin"),
                http_code=400,
            )
        except MemberNotFoundError:
            return api_response(
                ok=False,
                message=translations.get("member_not_found", "Member not found"),
                http_code=400,
            )

        return api_response(ok=True, message=msg)
