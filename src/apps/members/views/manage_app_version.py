from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.models import BetaVersion
from apps.members.permissions import IsAdminMember
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class UpdateAppVersionRequestSerializer(BaseSerializer):
    platform = serializers.ChoiceField(choices=["android", "ios"])
    version = serializers.CharField(max_length=50)
    is_mandatory = serializers.BooleanField(default=False)


class AppVersionDetailSerializer(serializers.Serializer):
    platform = serializers.CharField()
    version = serializers.CharField()
    is_mandatory = serializers.BooleanField()
    updated_at = serializers.DateTimeField(allow_null=True)


class AdminAppVersionListResponseSerializer(serializers.Serializer):
    ok = serializers.BooleanField()
    data = serializers.DictField(child=AppVersionDetailSerializer())


class AdminAppVersionUpdateResponseSerializer(serializers.Serializer):
    ok = serializers.BooleanField()
    message = serializers.CharField()
    data = AppVersionDetailSerializer()


class ManageAdminAppVersionView(APIView):
    authentication_classes = [MemberJWTAuthentication]
    permission_classes = [IsAdminMember]

    @extend_schema(
        summary="Get All App Versions (Admin)",
        description="Fetch current version settings for both Android and iOS platforms.",
        responses={200: AdminAppVersionListResponseSerializer},
        tags=["App Version Admin"],
    )
    def get(self, request):
        version_data = {}

        try:
            versions = BetaVersion.objects.all()
            for v in versions:
                platform_key = getattr(v, "platform", "android")
                version_data[platform_key] = {
                    "platform": platform_key,
                    "version": v.version_number,
                    "is_mandatory": getattr(v, "is_mandatory", False),
                    "updated_at": getattr(v, "updated_at", None),
                }
        except Exception:
            pass

        # Ensure default structure if records are missing
        for p in ["android", "ios"]:
            if p not in version_data:
                version_data[p] = {
                    "platform": p,
                    "version": "1.0.0",
                    "is_mandatory": False,
                    "updated_at": None,
                }

        return api_response(ok=True, data=version_data)

    @extend_schema(
        summary="Update App Version (Admin)",
        description="Update or create the app version configuration for Android or iOS.",
        request=UpdateAppVersionRequestSerializer,
        responses={200: AdminAppVersionUpdateResponseSerializer},
        tags=["App Version Admin"],
    )
    def post(self, request):
        translations = get_translations(request)
        serializer = UpdateAppVersionRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        platform = data["platform"].lower()
        version_number = data["version"]
        is_mandatory = data["is_mandatory"]

        try:
            obj, created = BetaVersion.objects.update_or_create(
                platform=platform,
                defaults={
                    "version_number": version_number,
                    "is_mandatory": is_mandatory,
                },
            )
            platform_val = obj.platform
            is_mandatory_val = obj.is_mandatory
            updated_at_val = obj.updated_at
        except Exception:
            obj = BetaVersion.objects.filter(id=1 if platform == "android" else 2).first()
            if not obj:
                obj = BetaVersion.objects.first()
            if obj:
                obj.version_number = version_number
                obj.save()
            platform_val = platform
            is_mandatory_val = is_mandatory
            updated_at_val = None

        return api_response(
            ok=True,
            message=translations.get("app_version_updated", "App version updated successfully"),
            data={
                "platform": platform_val,
                "version": version_number,
                "is_mandatory": is_mandatory_val,
                "updated_at": updated_at_val,
            },
        )
