from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.permissions import IsAdminMember
from apps.results.services.create_student_standard import create_student_standard
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class CreateStudentStandardRequestSerializer(BaseSerializer):
    standard = serializers.CharField(max_length=255)
    is_active = serializers.BooleanField(required=False, default=False)


class CreateStudentStandardView(APIView):
    authentication_classes = [MemberJWTAuthentication]
    permission_classes = [IsAdminMember]

    @extend_schema(request=CreateStudentStandardRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = CreateStudentStandardRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        standard = create_student_standard(standard=data["standard"], is_active=data.get("is_active", False))

        return api_response(
            ok=True, message=translations.get("student_created_successfully", "Standard created"), data={"id": standard.id}
        )
