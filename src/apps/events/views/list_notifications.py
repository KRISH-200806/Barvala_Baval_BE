from rest_framework.views import APIView

from apps.events.models import Notification
from main.responses import api_response
from main.translations import get_translations


class ListNotificationsView(APIView):
    def get(self, request):
        translations = get_translations(request)
        data = list(Notification.objects.all().values("id", "mobile_number", "message", "date", "status"))
        return api_response(
            ok=True,
            message=translations.get("notification_fetched_successfully", "Notification fetched successfully"),
            data=data,
        )
