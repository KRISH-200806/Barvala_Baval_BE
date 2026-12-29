from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.members.authentication import MemberJWTAuthentication
from apps.members.services.update_member_profile import update_member_profile
from main.responses import api_response
from main.serializers import BaseSerializer, ObjectIdOrIntField
from main.translations import get_translations


class UpdateMyProfileRequestSerializer(BaseSerializer):
    name = serializers.CharField(max_length=255, required=False)
    guj_name = serializers.CharField(max_length=255, required=False)
    father_name = serializers.CharField(max_length=255, required=False)
    guj_father_name = serializers.CharField(max_length=255, required=False)
    surname = serializers.CharField(max_length=255, required=False, allow_blank=True)
    guj_surname = serializers.CharField(max_length=255, required=False, allow_blank=True)
    email = serializers.EmailField(required=False)
    blood_group = serializers.CharField(max_length=5, required=False)
    resident_address = serializers.CharField(required=False)
    phone_number = serializers.CharField(max_length=15, required=False)
    date_of_birth = serializers.CharField(required=False)
    education = serializers.CharField(max_length=255, required=False)
    gender = serializers.ChoiceField(choices=["Male", "Female"], required=False, allow_null=True, allow_blank=True)
    village = ObjectIdOrIntField(required=False)
    sub_district = ObjectIdOrIntField(required=False)
    district = ObjectIdOrIntField(required=False)


class UpdateMyProfileView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=UpdateMyProfileRequestSerializer)
    def put(self, request):
        translations = get_translations(request)

        request_serializer = UpdateMyProfileRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        update_member_profile(
            member=request.user,
            name=data.get("name"),
            guj_name=data.get("guj_name"),
            father_name=data.get("father_name"),
            guj_father_name=data.get("guj_father_name"),
            surname=data.get("surname"),
            guj_surname=data.get("guj_surname"),
            email=data.get("email"),
            blood_group=data.get("blood_group"),
            resident_address=data.get("resident_address"),
            phone_number=data.get("phone_number"),
            date_of_birth=data.get("date_of_birth"),
            education=data.get("education"),
            gender=data.get("gender"),
            area_id=data.get("village"),
            sub_district_id=data.get("sub_district"),
            district_id=data.get("district"),
            profile_image=request.FILES.get("profile_image"),
        )

        return api_response(
            ok=True, message=translations.get("user_details_updated", "User details updated successfully")
        )
