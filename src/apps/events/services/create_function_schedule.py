from apps.events.models import FunctionSchedule


def create_function_schedule(*, title: str, date, description: str = "", display_no: str) -> FunctionSchedule:
    return FunctionSchedule.objects.create(title=title, date=date, description=description, display_no=display_no)
