from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.gallery.exceptions import SnehmilanYearNotFoundError
from apps.members.authentication import MemberJWTAuthentication
from apps.results.exceptions import InvalidResultYearError, StandardNotFoundError
from apps.results.services.create_user_result import create_user_result
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class CreateUserResultRequestSerializer(BaseSerializer):
    snehmilan_year_id = serializers.IntegerField()
    name = serializers.CharField(max_length=550, required=False, allow_blank=True)
    std = serializers.IntegerField(required=False)
    file = serializers.FileField()


class CreateUserResultView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=CreateUserResultRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = CreateUserResultRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            result = create_user_result(
                member=request.user,
                snehmilan_year_id=data["snehmilan_year_id"],
                name=data.get("name", ""),
                standard_id=data.get("std"),
                file=data["file"],
            )
        except SnehmilanYearNotFoundError:
            return api_response(
                ok=False, message=translations.get("year_not_found", "Year not found."), http_code=400
            )
        except InvalidResultYearError:
            return api_response(
                ok=False, message="Only future years are allowed", http_code=400
            )
        except StandardNotFoundError:
            return api_response(
                ok=False, message=translations.get("student_not_found", "Student not found"), http_code=400
            )

        return api_response(ok=True, message="Result created", data={"id": result.id})
