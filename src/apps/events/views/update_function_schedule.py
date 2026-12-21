from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.events.exceptions import FunctionScheduleNotFoundError
from apps.events.services.update_function_schedule import update_function_schedule
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class UpdateFunctionScheduleRequestSerializer(BaseSerializer):
    title = serializers.CharField(max_length=255, required=False)
    date = serializers.DateField(required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    display_no = serializers.CharField(max_length=254, required=False)


class UpdateFunctionScheduleView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=UpdateFunctionScheduleRequestSerializer)
    def put(self, request, id):
        translations = get_translations(request)

        request_serializer = UpdateFunctionScheduleRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            schedule = update_function_schedule(
                schedule_id=id,
                title=data.get("title"),
                date=data.get("date"),
                description=data.get("description"),
                display_no=data.get("display_no"),
            )
        except FunctionScheduleNotFoundError:
            return api_response(
                ok=False, message=translations.get("schedule_not_found", "Schedule not found"), http_code=400
            )

        return api_response(
            ok=True,
            message=translations.get("function_schedule_updated_successfully", "Function schedule updated successfully"),
            data={"id": schedule.id},
        )
