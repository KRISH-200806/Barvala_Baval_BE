from django.conf import settings
from django.core.mail import send_mail
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.views import APIView

from main.responses import api_response
from main.serializers import BaseSerializer
from main.translations import get_translations


class SendContactMessageRequestSerializer(BaseSerializer):
    mobile_number = serializers.CharField(max_length=15)
    name = serializers.CharField(max_length=255)
    email = serializers.EmailField()
    message = serializers.CharField()


class SendContactMessageView(APIView):
    @extend_schema(request=SendContactMessageRequestSerializer)
    def post(self, request):
        translations = get_translations(request)

        request_serializer = SendContactMessageRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        data = request_serializer.validated_data

        send_mail(
            "New Message from Member",
            f"You have received a new message from a member:\n\n"
            f"Name: {data['name']}\n"
            f"Mobile Number: {data['mobile_number']}\n"
            f"Email: {data['email']}\n\n"
            f"Message: {data['message']}\n",
            settings.EMAIL_HOST_USER,
            [settings.SUPPORT_EMAIL] if settings.SUPPORT_EMAIL else [settings.DEFAULT_FROM_EMAIL],
            fail_silently=False,
        )

        return api_response(
            ok=True, message=translations.get("message_sent_successfully", "Message sent successfully.")
        )
