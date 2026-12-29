from apps.events.models import Notification


def create_notification(*, mobile_number: str, message: str, date, status: bool = True) -> Notification:
    return Notification.objects.create(mobile_number=mobile_number, message=message, date=date, status=status)
