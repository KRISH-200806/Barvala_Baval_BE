from rest_framework.views import APIView

from apps.events.exceptions import FunctionScheduleNotFoundError
from apps.events.services.delete_function_schedule import delete_function_schedule
from apps.members.authentication import MemberJWTAuthentication
from main.responses import api_response
from main.translations import get_translations


class DeleteFunctionScheduleView(APIView):
    authentication_classes = [MemberJWTAuthentication]

    def delete(self, request, id):
        translations = get_translations(request)

        try:
            delete_function_schedule(schedule_id=id)
        except FunctionScheduleNotFoundError:
            return api_response(
                ok=False, message=translations.get("schedule_not_found", "Schedule not found"), http_code=400
            )

        return api_response(
            ok=True,
            message=translations.get("function_schedule_deleted_successfully", "Function schedule deleted successfully"),
        )
