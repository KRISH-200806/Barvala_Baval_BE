from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.events.exceptions import GalleryNotFoundError
from apps.events.services.update_gallery import update_gallery
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class UpdateGalleryRequestSerializer(BaseSerializer):
    title = serializers.CharField(max_length=255, required=False)
    type = serializers.CharField(required=False, allow_blank=True)
    status = serializers.BooleanField(required=False)


class UpdateGalleryView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=UpdateGalleryRequestSerializer)
    def put(self, request, id):
        translations = get_translations(request)

        request_serializer = UpdateGalleryRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            gallery = update_gallery(
                gallery_id=id,
                title=data.get("title"),
                gallery_type=data.get("type"),
                status=data.get("status"),
                images=request.FILES.getlist("images"),
            )
        except GalleryNotFoundError:
            return api_response(
                ok=False, message=translations.get("gallery_not_found", "Gallery not found"), http_code=400
            )

        return api_response(
            ok=True,
            message=translations.get("gallery_updated_successfully", "Gallery updated successfully"),
            data={"id": gallery.id, "title": gallery.title, "type": gallery.type, "status": gallery.status},
        )
