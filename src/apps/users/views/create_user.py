from drf_spectacular.utils import extend_schema
from rest_framework import serializers, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.exceptions import UserAlreadyExistsError
from apps.users.services.create_user import create_user
from main.serializers import BaseSerializer, ObjectIdField


class CreateUserRequestSerializer(BaseSerializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)
    phone_number = serializers.CharField(max_length=20, required=False, allow_blank=True)


class CreateUserResponseSerializer(BaseSerializer):
    id = ObjectIdField()
    username = serializers.CharField()
    email = serializers.EmailField()
    phone_number = serializers.CharField()


class CreateUserView(APIView):
    @extend_schema(request=CreateUserRequestSerializer, responses=CreateUserResponseSerializer)
    def post(self, request):
        request_serializer = CreateUserRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        try:
            user = create_user(
                username=data["username"],
                email=data["email"],
                password=data["password"],
                phone_number=data.get("phone_number", ""),
            )
        except UserAlreadyExistsError as e:
            raise ValidationError({"username": str(e)})

        response_serializer = CreateUserResponseSerializer(instance=user)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
