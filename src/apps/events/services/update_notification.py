from apps.events.exceptions import NotificationNotFoundError
from apps.events.models import Notification


def update_notification(
    *, notification_id: int, mobile_number: str | None = None, message: str | None = None, date=None, status: bool | None = None
) -> Notification:
    notification = Notification.objects.filter(id=notification_id).first()
    if not notification:
        raise NotificationNotFoundError("Notification not found")

    if mobile_number:
        notification.mobile_number = mobile_number
    if message:
        notification.message = message
    if date:
        notification.date = date
    if status is not None:
        notification.status = status
    notification.save()

    return notification
