from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.events.services.create_announcement import create_announcement
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations
from main.utils import get_full_media_url


class CreateAnnouncementRequestSerializer(BaseSerializer):
    title = serializers.CharField(max_length=255)
    date = serializers.DateField(input_formats=["%d-%m-%Y", "iso-8601"])
    show_result_button = serializers.BooleanField(required=False, default=False)
    image = serializers.FileField(required=False)


class CreateAnnouncementView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=CreateAnnouncementRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = CreateAnnouncementRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        announcement = create_announcement(
            title=data["title"],
            date=data["date"],
            show_result_button=data.get("show_result_button", False),
            image=data.get("image"),
        )

        return api_response(
            ok=True,
            message=translations.get("announcement_created_successfully", "Announcement created successfully"),
            announcement={
                "id": announcement.id,
                "title": announcement.title,
                "image": get_full_media_url(announcement.image, request),
                "date": announcement.date,
                "show_result_button": announcement.show_result_button,
            },
        )
