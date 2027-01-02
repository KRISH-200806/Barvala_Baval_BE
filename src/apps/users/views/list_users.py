from rest_framework import serializers
from rest_framework.generics import ListAPIView

from apps.users.models import User
from main.serializers import BaseModelSerializer


class UserListSerializer(BaseModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "phone_number", "role")
        read_only_fields = fields


class ListUsersView(ListAPIView):
    queryset = User.objects.only("id", "username", "email", "phone_number", "role").order_by("-id")
    serializer_class = UserListSerializer
