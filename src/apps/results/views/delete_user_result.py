from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.permissions import IsAdminMember
from apps.results.exceptions import ResultNotFoundError
from apps.results.services.delete_user_result import delete_user_result
from main.responses import api_response
from main.serializers import BaseSerializer, ObjectIdField
from main.translations import get_translations


class DeleteUserResultRequestSerializer(BaseSerializer):
    result_id = ObjectIdField()


class DeleteUserResultView(APIView):
    authentication_classes = [MemberJWTAuthentication]
    permission_classes = [IsAdminMember]

    @extend_schema(request=DeleteUserResultRequestSerializer)
    def delete(self, request):
        translations = get_translations(request)

        request_serializer = DeleteUserResultRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            delete_user_result(result_id=data["result_id"])
        except ResultNotFoundError:
            return api_response(
                ok=False, message=translations.get("student_not_found", "Result not found"), http_code=404
            )

        return api_response(ok=True, message="Result deleted")
