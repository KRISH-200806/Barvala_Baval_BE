import logging

from apps.events.models import Announcements
from main.notifications import send_notification

logger = logging.getLogger(__name__)


def create_announcement(*, title: str, date, show_result_button: bool = False, image=None) -> Announcements:
    announcement = Announcements.objects.create(
        title=title, image=image, date=date, show_result_button=show_result_button
    )

    try:
        image_url = announcement.image.url if announcement.image else None
        send_notification(message=title, heading="New Announcement", segments=["All"], image_url=image_url)
    except Exception:
        logger.exception("Failed to broadcast announcement notification")

    return announcement
