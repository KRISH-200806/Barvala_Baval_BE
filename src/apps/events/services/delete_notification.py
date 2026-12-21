from apps.events.exceptions import NotificationNotFoundError
from apps.events.models import Notification


def delete_notification(*, notification_id: int) -> None:
    notification = Notification.objects.filter(id=notification_id).first()
    if not notification:
        raise NotificationNotFoundError("Notification not found")
    notification.delete()
