from django.db import IntegrityError
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.geography.models import Area, District, SubDistrict
from apps.geography.utils import get_allowed_village_name
from apps.members.exceptions import MemberAlreadyExistsError, MobileNumberAlreadyRegisteredError
from apps.members.services.register_member import register_member
from main.responses import api_response
from main.serializers import BaseSerializer, ObjectIdField, ObjectIdOrIntField
from main.translations import get_translations


class RegisterMemberRequestSerializer(BaseSerializer):
    name = serializers.CharField(max_length=255)
    guj_name = serializers.CharField(max_length=255)
    father_name = serializers.CharField(max_length=255, required=False, allow_blank=True, allow_null=True)
    guj_father_name = serializers.CharField(max_length=255, required=False, allow_blank=True, allow_null=True)
    surname = serializers.CharField(max_length=255, required=False, allow_blank=True, allow_null=True, default="")
    guj_surname = serializers.CharField(max_length=255, required=False, allow_blank=True, allow_null=True, default="")
    district = ObjectIdOrIntField(required=False, allow_null=True)
    sub_district = ObjectIdOrIntField(required=False, allow_null=True)
    village = ObjectIdOrIntField(required=False, allow_null=True)
    mobile = serializers.CharField(max_length=15, required=False, allow_blank=True, allow_null=True, default="")
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)
    gender = serializers.ChoiceField(choices=["Male", "Female"], required=False, allow_null=True, allow_blank=True)
    date_of_birth = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    onesignal_id = serializers.CharField(required=False, allow_blank=True, default="")

    def validate(self, attrs):
        if not get_allowed_village_name():
            missing = {k: ["This field is required."] for k in ("district", "sub_district", "village") if not attrs.get(k)}
            if missing:
                raise serializers.ValidationError(missing)
        return attrs


class RegisterMemberResponseSerializer(BaseSerializer):
    id = ObjectIdField()


class RegisterMemberView(APIView):
    @extend_schema(request=RegisterMemberRequestSerializer, responses=RegisterMemberResponseSerializer)
    def post(self, request):
        translations = get_translations(request)
        request_serializer = RegisterMemberRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            member = register_member(
                name=data["name"],
                guj_name=data["guj_name"],
                father_name=data.get("father_name"),
                guj_father_name=data.get("guj_father_name"),
                surname=data.get("surname"),
                guj_surname=data.get("guj_surname"),
                district_id=data.get("district"),
                sub_district_id=data.get("sub_district"),
                area_id=data.get("village"),
                mobile_number=data.get("mobile") or "",
                email=data["email"],
                password=data["password"],
                gender=data.get("gender"),
                date_of_birth=data.get("date_of_birth"),
                onesignal_id=data.get("onesignal_id", ""),
            )
        except MemberAlreadyExistsError:
            return api_response(
                ok=False, message=translations.get("user_already_exists", "User already exists"), http_code=400
            )
        except MobileNumberAlreadyRegisteredError:
            return api_response(
                ok=False,
                message=translations.get("mobile_number_registered", "Mobile Number already registered"),
                http_code=400,
            )
        except (District.DoesNotExist, SubDistrict.DoesNotExist, Area.DoesNotExist) as e:
            return api_response(ok=False, message=f"{translations.get('error', 'Error')} --> {e}", http_code=400)
        except IntegrityError as e:
            return api_response(ok=False, message=f"{translations.get('error', 'Error')} --> {e}", http_code=400)

        response_serializer = RegisterMemberResponseSerializer(instance={"id": member.id})
        return api_response(
            ok=True,
            message=translations.get("registration_successful", "Registration successful"),
            data=response_serializer.data,
        )
