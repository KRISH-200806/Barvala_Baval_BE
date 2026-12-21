from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.members.models import BetaVersion
from main.cache import cached_json_response
from main.responses import api_response
from main.translations import get_translations


class GetAppVersionResponseSerializer(serializers.Serializer):
    ok = serializers.BooleanField()
    message = serializers.CharField()
    version = serializers.CharField()
    platform = serializers.CharField()
    is_mandatory = serializers.BooleanField()


class GetAppVersionView(APIView):
    authentication_classes = []
    permission_classes = []

    @extend_schema(
        summary="Get App Version (Android / iOS)",
        description="Fetch the latest app version and mandatory update status for Android or iOS platform.",
        parameters=[
            OpenApiParameter(
                name="platform",
                type=str,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Platform identifier: 'android' or 'ios'",
            ),
            OpenApiParameter(
                name="version_id",
                type=str,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Legacy identifier: '1' for android, '2' for ios",
            ),
        ],
        responses={200: GetAppVersionResponseSerializer},
        tags=["App Version"],
    )
    def get(self, request):
        translations = get_translations(request)
        platform_param = request.query_params.get("platform")
        version_id = request.query_params.get("version_id")

        if platform_param:
            platform = platform_param.lower()
        elif version_id == "1":
            platform = "android"
        elif version_id == "2":
            platform = "ios"
        else:
            platform = "android"

        if platform not in ["android", "ios"]:
            return api_response(
                ok=False,
                message=translations.get(
                    "invalid_platform", "Invalid platform. Use platform=android or platform=ios."
                ),
                http_code=400,
                version="0.0.0",
            )

        lang = getattr(request, "language", "en")

        def build():
            try:
                version = BetaVersion.objects.filter(platform=platform).first()
            except Exception:
                version = BetaVersion.objects.first()

            if not version:
                if platform == "android":
                    version = BetaVersion.objects.filter(id=1).first()
                elif platform == "ios":
                    version = BetaVersion.objects.filter(id=2).first()
                if not version:
                    version = BetaVersion.objects.first()

            if not version:
                return {
                    "status": False,
                    "message": translations.get("version_not_found", "App Version Not Found"),
                    "version": "0.0.0",
                }

            platform_val = getattr(version, "platform", platform)
            is_mandatory_val = getattr(version, "is_mandatory", False)

            return {
                "status": True,
                "message": translations.get("version_found", "App Version Found Successfully"),
                "version": version.version_number,
                "platform": platform_val,
                "is_mandatory": is_mandatory_val,
            }

        response = cached_json_response(
            request, cache_key=f"members:version_control:{platform}:{lang}", max_age=600, builder=build
        )
        if response.status_code == 200 and isinstance(response.data, dict) and response.data.get("status") is False:
            response.status_code = 400
        return response
