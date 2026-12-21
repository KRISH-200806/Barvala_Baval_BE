from apps.events.exceptions import FunctionScheduleNotFoundError
from apps.events.models import FunctionSchedule


def update_function_schedule(
    *, schedule_id: int, title: str | None = None, date=None, description: str | None = None, display_no: str | None = None
) -> FunctionSchedule:
    schedule = FunctionSchedule.objects.filter(id=schedule_id).first()
    if not schedule:
        raise FunctionScheduleNotFoundError("Schedule not found")

    if title:
        schedule.title = title
    if date:
        schedule.date = date
    if description:
        schedule.description = description
    if display_no:
        schedule.display_no = display_no
    schedule.save()

    return schedule
