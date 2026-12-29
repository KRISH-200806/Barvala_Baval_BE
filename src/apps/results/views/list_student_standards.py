from rest_framework.views import APIView

from apps.results.models import StudentStandard
from main.responses import api_response
from main.translations import get_translations


class ListStudentStandardsView(APIView):
    def get(self, request):
        translations = get_translations(request)
        standards = StudentStandard.objects.filter(is_active=True).order_by("id")
        data = [{"id": s.id, "standard": s.standard, "is_active": s.is_active} for s in standards]
        return api_response(
            ok=True, message=translations.get("standards_fetched", "Standards fetched successfully"), data=data
        )
