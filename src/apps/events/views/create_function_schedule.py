from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.events.services.create_function_schedule import create_function_schedule
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class CreateFunctionScheduleRequestSerializer(BaseSerializer):
    title = serializers.CharField(max_length=255)
    date = serializers.DateField()
    description = serializers.CharField(required=False, allow_blank=True, default="")
    display_no = serializers.CharField(max_length=254)


class CreateFunctionScheduleView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=CreateFunctionScheduleRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = CreateFunctionScheduleRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        schedule = create_function_schedule(
            title=data["title"], date=data["date"], description=data.get("description", ""), display_no=data["display_no"]
        )

        return api_response(
            ok=True,
            message=translations.get("function_schedule_created_successfully", "Function schedule created successfully"),
            data={"id": schedule.id},
        )
