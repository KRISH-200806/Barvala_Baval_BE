from apps.events.exceptions import FunctionScheduleNotFoundError
from apps.events.models import FunctionSchedule


def delete_function_schedule(*, schedule_id: int) -> None:
    schedule = FunctionSchedule.objects.filter(id=schedule_id).first()
    if not schedule:
        raise FunctionScheduleNotFoundError("Schedule not found")
    schedule.delete()
