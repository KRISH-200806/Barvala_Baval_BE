from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.events.exceptions import AnnouncementNotFoundError
from apps.events.services.update_announcement import update_announcement
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations
from main.utils import get_full_media_url


class UpdateAnnouncementRequestSerializer(BaseSerializer):
    title = serializers.CharField(max_length=255, required=False)
    date = serializers.DateField(required=False, input_formats=["%d-%m-%Y", "iso-8601"])
    show_result_button = serializers.BooleanField(required=False)
    image = serializers.FileField(required=False)


class UpdateAnnouncementView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=UpdateAnnouncementRequestSerializer)
    def put(self, request, id):
        translations = get_translations(request)

        request_serializer = UpdateAnnouncementRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            announcement = update_announcement(
                announcement_id=id,
                title=data.get("title"),
                date=data.get("date"),
                show_result_button=data.get("show_result_button"),
                image=data.get("image"),
            )
        except AnnouncementNotFoundError:
            return api_response(
                ok=False, message=translations.get("announcement_not_found", "Announcement not found"), http_code=400
            )

        return api_response(
            ok=True,
            message=translations.get("announcement_updated_successfully", "Announcement updated successfully"),
            announcement={
                "id": announcement.id,
                "title": announcement.title,
                "image": get_full_media_url(announcement.image, request),
                "date": announcement.date,
            },
        )
