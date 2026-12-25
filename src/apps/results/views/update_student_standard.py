from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.permissions import IsAdminMember
from apps.results.exceptions import StandardNotFoundError
from apps.results.services.update_student_standard import update_student_standard
from main.responses import api_response
from main.serializers import BaseSerializer, ObjectIdField
from main.translations import get_translations


class UpdateStudentStandardRequestSerializer(BaseSerializer):
    std_id = ObjectIdField()
    standard = serializers.CharField(max_length=255, required=False)
    is_active = serializers.BooleanField(required=False)


class UpdateStudentStandardView(APIView):
    authentication_classes = [MemberJWTAuthentication]
    permission_classes = [IsAdminMember]

    @extend_schema(request=UpdateStudentStandardRequestSerializer)
    def put(self, request):
        translations = get_translations(request)

        request_serializer = UpdateStudentStandardRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            standard = update_student_standard(
                standard_id=data["std_id"], standard=data.get("standard"), is_active=data.get("is_active")
            )
        except StandardNotFoundError:
            return api_response(
                ok=False, message=translations.get("student_not_found", "Standard not found"), http_code=404
            )

        return api_response(
            ok=True, message=translations.get("student_updated_successfully", "Standard updated"), data={"id": standard.id}
        )
