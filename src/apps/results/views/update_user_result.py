from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.gallery.exceptions import SnehmilanYearNotFoundError
from apps.members.authentication import MemberJWTAuthentication
from apps.results.exceptions import InvalidResultYearError, ResultNotFoundError, StandardNotFoundError
from apps.results.services.update_user_result import update_user_result
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class UpdateUserResultRequestSerializer(BaseSerializer):
    result_id = serializers.IntegerField()
    snehmilan_year_id = serializers.IntegerField(required=False)
    name = serializers.CharField(max_length=550, required=False, allow_blank=True)
    std = serializers.IntegerField(required=False)
    file = serializers.FileField(required=False)


class UpdateUserResultView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=UpdateUserResultRequestSerializer)
    def put(self, request):
        translations = get_translations(request)

        request_serializer = UpdateUserResultRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            result = update_user_result(
                result_id=data["result_id"],
                snehmilan_year_id=data.get("snehmilan_year_id"),
                name=data.get("name"),
                standard_id=data.get("std"),
                file=data.get("file"),
            )
        except ResultNotFoundError:
            return api_response(
                ok=False, message=translations.get("student_not_found", "Result not found"), http_code=404
            )
        except SnehmilanYearNotFoundError:
            return api_response(
                ok=False, message=translations.get("year_not_found", "Year not found."), http_code=400
            )
        except InvalidResultYearError:
            return api_response(ok=False, message="Only future years are allowed", http_code=400)
        except StandardNotFoundError:
            return api_response(
                ok=False, message=translations.get("student_not_found", "Student not found"), http_code=400
            )

        return api_response(ok=True, message="Result updated", data={"id": result.id})
