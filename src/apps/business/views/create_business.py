from django.core.cache import cache
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from apps.business.services.create_business import create_business
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class CreateBusinessRequestSerializer(BaseSerializer):
    category = serializers.IntegerField()
    sub_category = serializers.IntegerField()
    name = serializers.CharField(max_length=250)
    address = serializers.CharField()
    whatsapp = serializers.CharField(max_length=15)
    phone = serializers.CharField(max_length=15)
    banner = serializers.FileField(required=False, allow_null=True)


class CreateBusinessResponseSerializer(BaseSerializer):
    id = serializers.IntegerField()


class CreateBusinessView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    @extend_schema(request=CreateBusinessRequestSerializer, responses=CreateBusinessResponseSerializer)
    def post(self, request):
        translations = get_translations(request)

        idempotency_key = request.headers.get("Idempotency-Key")
        cache_key = f"idempotency:business_create:{request.user.id}:{idempotency_key}" if idempotency_key else None
        if cache_key:
            cached_payload = cache.get(cache_key)
            if cached_payload is not None:
                return api_response(
                    ok=True,
                    message=cached_payload["message"],
                    data=cached_payload["data"],
                )

        request_serializer = CreateBusinessRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        business = create_business(
            member=request.user,
            category_id=data["category"],
            sub_category_id=data["sub_category"],
            name=data["name"],
            address=data["address"],
            whatsapp=data["whatsapp"],
            phone=data["phone"],
            banner=data.get("banner"),
        )

        response_serializer = CreateBusinessResponseSerializer(instance={"id": business.id})
        message = translations.get("business_created", "Business created successfully")
        if cache_key:
            cache.set(cache_key, {"message": message, "data": response_serializer.data}, timeout=86400)
        return api_response(
            ok=True,
            message=message,
            data=response_serializer.data,
        )
