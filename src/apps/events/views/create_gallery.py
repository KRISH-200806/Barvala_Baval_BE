from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.events.services.create_gallery import create_gallery
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class CreateGalleryRequestSerializer(BaseSerializer):
    title = serializers.CharField(max_length=255)
    type = serializers.CharField(required=False, allow_blank=True, default="")
    status = serializers.BooleanField(required=False, default=True)


class CreateGalleryView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=CreateGalleryRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = CreateGalleryRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        gallery = create_gallery(
            title=data["title"],
            gallery_type=data.get("type", ""),
            status=data.get("status", True),
            images=request.FILES.getlist("images"),
        )

        return api_response(
            ok=True,
            message=translations.get("gallery_created_successfully", "Gallery created successfully"),
            data={"id": gallery.id, "title": gallery.title, "type": gallery.type, "status": gallery.status},
        )
