from rest_framework.views import APIView

from apps.events.models import FunctionSchedule
from main.responses import api_response
from main.translations import get_translations


class ListFunctionSchedulesView(APIView):
    def get(self, request):
        translations = get_translations(request)
        data = list(FunctionSchedule.objects.all().values("id", "title", "date", "description", "display_no"))
        return api_response(
            ok=True,
            message=translations.get("function_schedule_fetched_successfully", "Function schedule fetched successfully"),
            data=data,
        )
