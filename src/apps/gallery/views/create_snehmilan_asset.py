from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.gallery.services.create_snehmilan_asset import create_snehmilan_asset
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class CreateSnehmilanAssetRequestSerializer(BaseSerializer):
    year = serializers.CharField(max_length=250)
    url = serializers.CharField(max_length=255)


class CreateSnehmilanAssetView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=CreateSnehmilanAssetRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = CreateSnehmilanAssetRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        asset = create_snehmilan_asset(year=data["year"], url=data["url"])

        return api_response(
            ok=True,
            message=translations.get("data_stored_successfully", "Data stored successfully"),
            data={"id": asset.id} if asset else None,
        )
